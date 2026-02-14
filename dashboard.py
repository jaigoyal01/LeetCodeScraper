"""
Streamlit Dashboard for LeetCode Interview Prep Data
Run with: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import json
import subprocess
import sys
from collections import Counter

from config import SUPABASE_URL, SUPABASE_KEY

st.set_page_config(page_title="LeetCode Interview Prep", layout="wide")


# --- Data Loading ---

def get_client():
    from supabase import create_client
    return create_client(SUPABASE_URL, SUPABASE_KEY)


@st.cache_data(ttl=60)
def load_posts():
    data = get_client().table('posts').select('*').order('first_scraped_at', desc=True).execute().data
    return pd.DataFrame(data) if data else pd.DataFrame()


@st.cache_data(ttl=60)
def load_tags():
    data = get_client().table('post_tags').select('*').execute().data
    return pd.DataFrame(data) if data else pd.DataFrame()


@st.cache_data(ttl=60)
def load_extractions():
    data = get_client().table('ai_extractions').select('*').execute().data
    return pd.DataFrame(data) if data else pd.DataFrame()


@st.cache_data(ttl=60)
def load_scrape_runs():
    data = get_client().table('scrape_runs').select('*').order('started_at', desc=True).execute().data
    return pd.DataFrame(data) if data else pd.DataFrame()


@st.cache_data(ttl=60)
def load_company_summaries():
    data = get_client().table('company_summaries').select('*').execute().data
    return pd.DataFrame(data) if data else pd.DataFrame()


def enrich_posts(posts_df, tags_df, extractions_df):
    """Merge posts with their tags and AI extractions."""
    if posts_df.empty:
        return posts_df

    # Merge AI extractions
    if not extractions_df.empty:
        ext = extractions_df.groupby('post_id').first().reset_index()[['post_id', 'structured_data']]
        posts_df = posts_df.merge(ext, left_on='id', right_on='post_id', how='left', suffixes=('', '_ext'))
        posts_df['ai_data'] = posts_df['structured_data'].apply(parse_json_field)
    else:
        posts_df['ai_data'] = [{}] * len(posts_df)

    # Extract AI fields - handle both old "company" (string) and new "companies" (list) formats
    def get_ai_companies(x):
        companies = x.get('companies', []) or []
        if isinstance(companies, list) and companies:
            return companies
        single = x.get('company', '') or ''
        return [single] if single else []

    posts_df['ai_companies'] = posts_df['ai_data'].apply(get_ai_companies)
    posts_df['ai_difficulty'] = posts_df['ai_data'].apply(lambda x: x.get('difficulty', '') or '')
    posts_df['ai_outcome'] = posts_df['ai_data'].apply(lambda x: x.get('outcome', '') or '')
    posts_df['ai_role'] = posts_df['ai_data'].apply(lambda x: x.get('role', '') or '')
    posts_df['ai_level'] = posts_df['ai_data'].apply(lambda x: x.get('level', '') or '')
    posts_df['is_interview'] = posts_df['ai_data'].apply(lambda x: x.get('is_interview_experience', False))
    posts_df['ai_rounds'] = posts_df['ai_data'].apply(lambda x: x.get('round_types', []) or [])
    posts_df['ai_topics'] = posts_df['ai_data'].apply(lambda x: x.get('topics_asked', []) or [])
    posts_df['ai_questions'] = posts_df['ai_data'].apply(lambda x: x.get('key_questions', []) or [])
    posts_df['ai_tips'] = posts_df['ai_data'].apply(lambda x: x.get('tips', []) or [])
    posts_df['ai_summary'] = posts_df['ai_data'].apply(lambda x: x.get('summary', '') or '')

    # Merge keyword tags - aggregate by post
    if not tags_df.empty:
        company_tags = tags_df[tags_df['tag_type'] == 'company'].groupby('post_id')['tag_value'].apply(list).reset_index()
        company_tags.columns = ['tag_post_id', 'kw_companies']
        posts_df = posts_df.merge(company_tags, left_on='id', right_on='tag_post_id', how='left')
        posts_df['kw_companies'] = posts_df['kw_companies'].apply(lambda x: x if isinstance(x, list) else [])
    else:
        posts_df['kw_companies'] = [[] for _ in range(len(posts_df))]

    # Merge AI companies + keyword companies (deduplicated, AI first)
    def merge_companies(row):
        seen = set()
        merged = []
        for c in row['ai_companies'] + row['kw_companies']:
            if c and c.lower() not in seen:
                seen.add(c.lower())
                merged.append(c)
        return merged

    posts_df['all_companies'] = posts_df.apply(merge_companies, axis=1)
    posts_df['company'] = posts_df['all_companies'].apply(lambda x: x[0] if x else '')

    # Category: use AI-detected category when source is empty, fallback to "general"
    posts_df['ai_category'] = posts_df['ai_data'].apply(lambda x: x.get('post_category', '') or '')
    posts_df['source_category'] = posts_df['source_category'].fillna('')
    posts_df['source_category'] = posts_df.apply(
        lambda r: r['source_category'] if r['source_category'] else (r['ai_category'] if r['ai_category'] else 'general'),
        axis=1
    )

    # Use actual post date (timestamp_raw) not scrape date
    posts_df['date'] = posts_df['timestamp_raw'].fillna('')

    return posts_df


def parse_json_field(val):
    if isinstance(val, dict):
        return val
    if isinstance(val, str):
        try:
            return json.loads(val)
        except (json.JSONDecodeError, TypeError):
            return {}
    return {}


# --- Sidebar Filters ---

def render_sidebar(df):
    st.sidebar.header("Filters")

    # Collect all unique companies from multi-company lists
    all_company_set = set()
    for company_list in df['all_companies']:
        if isinstance(company_list, list):
            for c in company_list:
                if c:
                    all_company_set.add(c)
    companies = sorted(all_company_set)
    selected_company = st.sidebar.selectbox("Company", ["All"] + companies)

    categories = sorted(df['source_category'].dropna().unique().tolist())
    categories = [c for c in categories if c]
    selected_category = st.sidebar.selectbox("Category", ["All"] + categories)

    selected_difficulty = st.sidebar.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])
    selected_outcome = st.sidebar.selectbox("Outcome", ["All", "Offer", "Reject", "Pending", "Unknown"])

    min_votes = st.sidebar.slider("Min Votes", 0, int(df['votes_numeric'].max()) if len(df) else 100, 0)
    min_views = st.sidebar.slider("Min Views", 0, int(df['views_numeric'].max()) if len(df) else 1000, 0)

    search = st.sidebar.text_input("Search (title/content)")

    # Apply filters
    filtered = df.copy()
    if selected_company != "All":
        filtered = filtered[filtered['all_companies'].apply(lambda x: selected_company in x if isinstance(x, list) else False)]
    if selected_category != "All":
        filtered = filtered[filtered['source_category'] == selected_category]
    if selected_difficulty != "All":
        filtered = filtered[filtered['ai_difficulty'] == selected_difficulty]
    if selected_outcome != "All":
        filtered = filtered[filtered['ai_outcome'] == selected_outcome]
    filtered = filtered[filtered['votes_numeric'] >= min_votes]
    filtered = filtered[filtered['views_numeric'] >= min_views]
    if search:
        search_lower = search.lower()
        filtered = filtered[
            filtered['title'].str.lower().str.contains(search_lower, na=False) |
            filtered['complete_content'].str.lower().str.contains(search_lower, na=False)
        ]

    return filtered


# --- Tab: Overview ---

def render_overview(df):
    if df.empty:
        st.info("No data yet. Use the 'Scrape New Posts' tab to fetch some posts.")
        return

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Posts", len(df))
    col2.metric("Companies", df['company'].nunique())
    col3.metric("Avg Content Length", f"{df['content_length'].mean():.0f} chars")
    interview_pct = df['is_interview'].sum() / len(df) * 100 if len(df) else 0
    col4.metric("Interview Posts", f"{interview_pct:.0f}%")

    st.divider()

    # Charts
    col_left, col_right = st.columns(2)

    with col_left:
        # Top companies
        company_counts = df['company'].value_counts().head(10)
        company_counts = company_counts[company_counts.index != '']
        if not company_counts.empty:
            st.subheader("Top Companies")
            st.bar_chart(company_counts)

        # Topics
        all_topics = []
        for topics in df['ai_topics']:
            if isinstance(topics, list):
                all_topics.extend(topics)
        if all_topics:
            topic_counts = pd.Series(Counter(all_topics)).sort_values(ascending=False).head(10)
            st.subheader("Most Common Topics")
            st.bar_chart(topic_counts)

    with col_right:
        # Difficulty
        diff_counts = df[df['ai_difficulty'] != '']['ai_difficulty'].value_counts()
        if not diff_counts.empty:
            st.subheader("Difficulty Distribution")
            st.bar_chart(diff_counts)

        # Outcomes
        outcome_counts = df[df['ai_outcome'] != '']['ai_outcome'].value_counts()
        if not outcome_counts.empty:
            st.subheader("Outcome Distribution")
            st.bar_chart(outcome_counts)

        # Round types
        all_rounds = []
        for rounds in df['ai_rounds']:
            if isinstance(rounds, list):
                all_rounds.extend(rounds)
        if all_rounds:
            round_counts = pd.Series(Counter(all_rounds)).sort_values(ascending=False).head(10)
            st.subheader("Round Types")
            st.bar_chart(round_counts)


def _render_post_detail(row):
    """Render the detail view for a single post."""
    companies_str = ', '.join(row.get('all_companies', [])) if row.get('all_companies') else ''
    st.markdown(f"### {row.get('title', 'Untitled')}")
    if companies_str:
        st.markdown(f"**Companies:** {companies_str}")

    col1, col2, col3, col4 = st.columns(4)
    col1.write(f"**Author:** {row.get('author', 'Unknown')}")
    col2.write(f"**Votes:** {row.get('votes_numeric', 0)}")
    col3.write(f"**Views:** {row.get('views_numeric', 0)}")
    col4.write(f"**Length:** {row.get('content_length', 0)} chars")

    if row.get('url'):
        st.markdown(f"[Open on LeetCode]({row['url']})")

    # AI extraction
    ai = row.get('ai_data', {})
    if ai and ai.get('is_interview_experience'):
        st.markdown("---")
        st.markdown("**AI Analysis:**")
        c1, c2, c3 = st.columns(3)
        ai_companies = ai.get('companies', []) or ([ai['company']] if ai.get('company') else [])
        c1.write(f"**Companies:** {', '.join(ai_companies) if ai_companies else 'N/A'}")
        c2.write(f"**Role:** {ai.get('role', 'N/A')} ({ai.get('level', '')})")
        c3.write(f"**Difficulty:** {ai.get('difficulty', 'N/A')} | **Outcome:** {ai.get('outcome', 'N/A')}")

        if ai.get('round_types'):
            st.write(f"**Rounds:** {', '.join(ai['round_types'])}")
        if ai.get('topics_asked'):
            st.write(f"**Topics:** {', '.join(ai['topics_asked'])}")
        if ai.get('key_questions'):
            st.write("**Questions Asked:**")
            for q in ai['key_questions']:
                st.write(f"  - {q}")
        if ai.get('tips'):
            st.write("**Tips:**")
            for t in ai['tips']:
                st.write(f"  - {t}")
        if ai.get('summary'):
            st.write(f"**Summary:** {ai['summary']}")

    # Full content
    st.markdown("---")
    st.markdown("**Full Content:**")
    st.text(row.get('complete_content', 'No content available')[:3000])


# --- Tab: Browse Posts ---

def render_browse(df):
    if df.empty:
        st.info("No posts match your filters.")
        return

    st.subheader(f"Showing {len(df)} posts")

    # Build display dataframe with selectable rows
    df_reset = df.reset_index(drop=True)
    display_df = df_reset[['title', 'url', 'all_companies', 'ai_difficulty', 'ai_outcome', 'votes_numeric', 'views_numeric', 'source_category', 'date']].copy()
    display_df['Companies'] = display_df['all_companies'].apply(lambda x: ', '.join(x) if x else '')
    display_df['Title'] = display_df['title']
    display_df = display_df.rename(columns={
        'ai_difficulty': 'Difficulty',
        'ai_outcome': 'Outcome',
        'votes_numeric': 'Votes',
        'views_numeric': 'Views',
        'source_category': 'Category',
        'date': 'Date',
    })

    event = st.dataframe(
        display_df[['Title', 'Companies', 'Difficulty', 'Outcome', 'Votes', 'Views', 'Category', 'Date']],
        use_container_width=True,
        height=400,
        column_config={
            "Title": st.column_config.TextColumn("Title", width="large"),
            "Companies": st.column_config.TextColumn("Companies", width="medium"),
        },
        on_select="rerun",
        selection_mode="single-row",
    )

    # Show selected post detail
    selected_rows = event.selection.rows if event.selection else []
    if selected_rows:
        idx = selected_rows[0]
        row = df_reset.iloc[idx]
        _render_post_detail(row)
    else:
        st.info("Click a row in the table above to view post details.")

    # All posts as individual expanders (toggle/accordion style)
    st.divider()
    st.subheader("All Posts")
    for _, row in df_reset.iterrows():
        companies_str = ', '.join(row.get('all_companies', [])) if row.get('all_companies') else ''
        with st.expander(f"{row.get('title', 'Untitled')} | {companies_str} | {row.get('ai_difficulty', '')}"):
            _render_post_detail(row)


# --- Tab: Company Deep Dive ---

def render_company(df):
    companies = sorted(df[df['company'] != '']['company'].unique().tolist())
    if not companies:
        st.info("No companies detected yet. Scrape more posts with --tag or --ai-extract.")
        return

    selected = st.selectbox("Select Company", companies)
    company_df = df[df['company'] == selected]

    if company_df.empty:
        st.warning(f"No posts found for {selected}.")
        return

    # Stats
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Posts", len(company_df))
    interview_df = company_df[company_df['is_interview']]
    col2.metric("Interview Posts", len(interview_df))

    difficulties = interview_df['ai_difficulty'].value_counts()
    avg_diff = difficulties.index[0] if not difficulties.empty else "N/A"
    col3.metric("Common Difficulty", avg_diff)

    outcomes = interview_df['ai_outcome'].value_counts()
    offers = outcomes.get('Offer', 0)
    total_outcomes = outcomes.sum()
    rate = f"{offers}/{total_outcomes}" if total_outcomes > 0 else "N/A"
    col4.metric("Offer Rate", rate)

    # Topics for this company
    all_topics = []
    for topics in company_df['ai_topics']:
        if isinstance(topics, list):
            all_topics.extend(topics)
    if all_topics:
        st.subheader("Common Topics")
        st.bar_chart(pd.Series(Counter(all_topics)).sort_values(ascending=False).head(10))

    # Posts list
    st.subheader("Posts")
    for _, row in company_df.iterrows():
        with st.expander(f"{row['title'][:80]} | {row.get('ai_difficulty', '')} | {row.get('ai_outcome', '')}"):
            st.write(f"**Author:** {row.get('author', '')} | **Votes:** {row.get('votes_numeric', 0)} | **Views:** {row.get('views_numeric', 0)}")
            if row.get('ai_summary'):
                st.write(f"**Summary:** {row['ai_summary']}")
            if row.get('ai_questions') and isinstance(row['ai_questions'], list):
                st.write("**Questions:**")
                for q in row['ai_questions']:
                    st.write(f"  - {q}")
            st.text(row.get('complete_content', '')[:2000])

    # Company summary from DB
    summaries_df = load_company_summaries()
    if not summaries_df.empty:
        match = summaries_df[summaries_df['company_name'].str.lower() == selected.lower()]
        if not match.empty:
            st.subheader("AI-Generated Prep Guide")
            st.markdown(match.iloc[0].get('summary_text', ''))


# --- Tab: Scrape History ---

def render_history():
    runs_df = load_scrape_runs()
    if runs_df.empty:
        st.info("No scrape runs recorded yet.")
        return

    st.subheader(f"{len(runs_df)} Scrape Runs")
    display = runs_df[['started_at', 'scrape_method', 'categories', 'new_posts', 'updated_posts', 'skipped_duplicates', 'status']].copy()
    display.columns = ['Started', 'Method', 'Categories', 'New', 'Updated', 'Skipped', 'Status']
    st.dataframe(display, use_container_width=True)


# --- Tab: Scrape New Posts ---

def render_scraper():
    st.subheader("Scrape New Posts")
    st.write("Trigger a new scrape directly from the dashboard.")

    col1, col2, col3 = st.columns(3)
    with col1:
        category = st.selectbox("Category", [
            "all", "interview-question", "system-design", "career",
            "compensation", "general-discussion", "study-guide"
        ])
    with col2:
        max_posts = st.slider("Max Posts", 1, 50, 10)
    with col3:
        method = st.selectbox("Method", ["selenium", "auto"])

    # Filters
    with st.expander("Scrape Filters", expanded=False):
        fcol1, fcol2 = st.columns(2)
        with fcol1:
            keywords = st.text_input("Keywords (comma-separated)", placeholder="Google, Amazon, System Design")
            exclude_keywords = st.text_input("Exclude keywords", placeholder="beginner, spam")
        with fcol2:
            min_votes = st.number_input("Min Votes", min_value=0, value=0)
            min_views = st.number_input("Min Views", min_value=0, value=0)

    options = st.columns(3)
    with options[0]:
        use_tag = st.checkbox("Auto-tag", value=True)
    with options[1]:
        use_ai = st.checkbox("AI Extract", value=False)
    with options[2]:
        force_rescrape = st.checkbox("Force re-scrape", value=False)

    if st.button("Scrape Now", type="primary"):
        cmd = [
            sys.executable, "-u", "scraper_with_filters.py",
            "--max-posts", str(max_posts),
            "--category", category,
            "--scrape-method", method,
            "--use-db",
            "--output-format", "json",
        ]
        if use_tag:
            cmd.append("--tag")
        if use_ai:
            cmd.append("--ai-extract")
        if force_rescrape:
            cmd.append("--force-rescrape")
        if keywords:
            cmd.extend(["--keywords", keywords])
        if exclude_keywords:
            cmd.extend(["--exclude-keywords", exclude_keywords])
        if min_votes > 0:
            cmd.extend(["--min-votes", str(min_votes)])
        if min_views > 0:
            cmd.extend(["--min-views", str(min_views)])

        import os as _os
        env = {**_os.environ, 'PYTHONIOENCODING': 'utf-8'}

        # Stream output in real-time
        status_area = st.empty()
        log_area = st.empty()
        progress_bar = st.progress(0, text="Starting scraper...")

        log_lines = []
        phase = "Starting"

        try:
            process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, env=env, encoding='utf-8', errors='replace',
            )

            for line in iter(process.stdout.readline, ''):
                line = line.rstrip()
                if not line:
                    continue
                log_lines.append(line)

                # Update phase and progress based on output
                if "PHASE 1" in line or "Extracting post" in line:
                    phase = "Phase 1: Finding posts"
                    progress_bar.progress(15, text=phase)
                elif "Found" in line and "post links" in line:
                    phase = "Phase 1: Posts found"
                    progress_bar.progress(25, text=line.strip())
                elif "Processing post" in line and "PHASE" not in line:
                    progress_bar.progress(30, text=line.strip())
                elif "Scroll" in line:
                    progress_bar.progress(20, text=line.strip())
                elif "PHASE 2" in line or "EXTRACTING COMPLETE" in line:
                    phase = "Phase 2: Fetching full content"
                    progress_bar.progress(40, text=phase)
                elif "Extracted complete content" in line:
                    progress_bar.progress(55, text=line.strip())
                elif "Tagged" in line:
                    phase = "Tagging posts"
                    progress_bar.progress(65, text=line.strip())
                elif "AI extracting" in line:
                    phase = "AI extraction"
                    progress_bar.progress(75, text=line.strip())
                elif "AI extraction complete" in line:
                    progress_bar.progress(85, text=line.strip())
                elif "Database:" in line:
                    progress_bar.progress(90, text=line.strip())
                elif "Saved JSON" in line or "Saved Excel" in line:
                    progress_bar.progress(95, text=line.strip())
                elif "Completed" in line or "SUMMARY" in line:
                    progress_bar.progress(100, text="Done!")

                # Show latest status
                status_area.text(f"Status: {phase}")
                log_area.code("\n".join(log_lines[-20:]), language="text")

            process.wait(timeout=300)

            if process.returncode == 0:
                progress_bar.progress(100, text="Scrape completed!")
                st.success(f"Scrape completed! Check the logs below for details.")
                load_posts.clear()
                load_tags.clear()
                load_extractions.clear()
                load_scrape_runs.clear()
            else:
                st.error("Scrape failed! Check logs below.")

        except subprocess.TimeoutExpired:
            process.kill()
            st.error("Scrape timed out after 5 minutes.")
        except Exception as e:
            st.error(f"Error: {e}")

        with st.expander("Full Scraper Log", expanded=False):
            st.code("\n".join(log_lines), language="text")


# --- Main ---

def main():
    st.title("LeetCode Interview Prep Dashboard")

    # Load data
    posts_df = load_posts()
    tags_df = load_tags()
    extractions_df = load_extractions()

    if posts_df.empty:
        st.warning("No data in database. Use the 'Scrape New Posts' tab to get started.")
        tab_scrape = st.container()
        with tab_scrape:
            render_scraper()
        return

    # Enrich posts
    df = enrich_posts(posts_df, tags_df, extractions_df)

    # Sidebar filters
    filtered_df = render_sidebar(df)

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Overview", "Browse Posts", "Company Deep Dive", "Scrape History", "Scrape New Posts"
    ])

    with tab1:
        render_overview(filtered_df)
    with tab2:
        render_browse(filtered_df)
    with tab3:
        render_company(filtered_df)
    with tab4:
        render_history()
    with tab5:
        render_scraper()


if __name__ == "__main__":
    main()
