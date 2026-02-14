-- LeetcodeScrapper Database Schema for Supabase

-- Posts table: stores all scraped discussion posts
CREATE TABLE IF NOT EXISTS posts (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    leetcode_post_id TEXT UNIQUE NOT NULL,
    url TEXT NOT NULL,
    title TEXT,
    author TEXT,
    timestamp_raw TEXT,
    timestamp_parsed TIMESTAMPTZ,
    votes_raw TEXT,
    votes_numeric INTEGER DEFAULT 0,
    comments_raw TEXT,
    comments_numeric INTEGER DEFAULT 0,
    views_raw TEXT,
    views_numeric INTEGER DEFAULT 0,
    preview_content TEXT,
    complete_content TEXT,
    content_length INTEGER DEFAULT 0,
    source_category TEXT,
    scrape_method TEXT,
    first_scraped_at TIMESTAMPTZ DEFAULT now(),
    last_updated_at TIMESTAMPTZ DEFAULT now(),
    content_hash TEXT
);

CREATE INDEX IF NOT EXISTS idx_posts_leetcode_id ON posts(leetcode_post_id);
CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(source_category);
CREATE INDEX IF NOT EXISTS idx_posts_author ON posts(author);
CREATE INDEX IF NOT EXISTS idx_posts_timestamp ON posts(timestamp_parsed);

-- Scrape runs: tracks each scraping session
CREATE TABLE IF NOT EXISTS scrape_runs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    started_at TIMESTAMPTZ DEFAULT now(),
    completed_at TIMESTAMPTZ,
    scrape_method TEXT,
    categories TEXT[],
    total_found INTEGER DEFAULT 0,
    new_posts INTEGER DEFAULT 0,
    updated_posts INTEGER DEFAULT 0,
    skipped_duplicates INTEGER DEFAULT 0,
    filters_applied JSONB,
    status TEXT DEFAULT 'running'
);

-- Post tags: company, role, round type, topic tags for posts
CREATE TABLE IF NOT EXISTS post_tags (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
    tag_type TEXT NOT NULL,
    tag_value TEXT NOT NULL,
    confidence FLOAT DEFAULT 1.0,
    source TEXT DEFAULT 'keyword_match',
    created_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE(post_id, tag_type, tag_value)
);

CREATE INDEX IF NOT EXISTS idx_tags_post ON post_tags(post_id);
CREATE INDEX IF NOT EXISTS idx_tags_type_value ON post_tags(tag_type, tag_value);

-- AI extractions: structured data extracted by LLM
CREATE TABLE IF NOT EXISTS ai_extractions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    post_id UUID REFERENCES posts(id) ON DELETE CASCADE,
    extraction_type TEXT NOT NULL,
    model_used TEXT,
    prompt_version TEXT,
    raw_response JSONB,
    structured_data JSONB,
    tokens_used INTEGER,
    cost_usd FLOAT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_extractions_post ON ai_extractions(post_id);

-- Company summaries: AI-generated interview prep guides
CREATE TABLE IF NOT EXISTS company_summaries (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    company_name TEXT UNIQUE NOT NULL,
    total_posts INTEGER DEFAULT 0,
    summary_text TEXT,
    interview_patterns JSONB,
    common_topics TEXT[],
    difficulty_distribution JSONB,
    last_updated_at TIMESTAMPTZ DEFAULT now()
);
