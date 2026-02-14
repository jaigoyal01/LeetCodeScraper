"""
Rule-based tagging engine for extracting companies, roles, round types, and topics from posts.
"""

import re
from typing import List, Dict

# Company name -> list of aliases (case-insensitive matching)
KNOWN_COMPANIES = {
    # FAANG/MAANG
    "Google": ["google", "alphabet", "googler", "goog"],
    "Amazon": ["amazon", "aws", "amazonian"],
    "Apple": ["apple"],
    "Meta": ["meta", "facebook", "fb", "instagram", "whatsapp"],
    "Microsoft": ["microsoft", "msft", "azure"],
    "Netflix": ["netflix"],
    # Big Tech
    "Nvidia": ["nvidia"],
    "Tesla": ["tesla"],
    "Uber": ["uber"],
    "Lyft": ["lyft"],
    "Airbnb": ["airbnb"],
    "X/Twitter": ["twitter", "x.com"],
    "Stripe": ["stripe"],
    "Palantir": ["palantir"],
    "Salesforce": ["salesforce"],
    "Oracle": ["oracle"],
    "IBM": ["ibm"],
    "Adobe": ["adobe"],
    "LinkedIn": ["linkedin"],
    "Snap": ["snap", "snapchat"],
    "Spotify": ["spotify"],
    "Databricks": ["databricks"],
    "Snowflake": ["snowflake"],
    "Coinbase": ["coinbase"],
    "Robinhood": ["robinhood"],
    "DoorDash": ["doordash"],
    "Instacart": ["instacart"],
    "Pinterest": ["pinterest"],
    "Reddit": ["reddit"],
    "TikTok": ["tiktok", "bytedance"],
    "Visa": ["visa"],
    "JPMorgan": ["jpmorgan", "jp morgan", "chase"],
    "Goldman Sachs": ["goldman sachs", "goldman"],
    "Morgan Stanley": ["morgan stanley"],
    "Bloomberg": ["bloomberg"],
    "Citadel": ["citadel"],
    "Two Sigma": ["two sigma"],
    "Jane Street": ["jane street"],
    "DE Shaw": ["de shaw", "d.e. shaw"],
    "Samsung": ["samsung"],
    "Intel": ["intel"],
    "Qualcomm": ["qualcomm"],
    "Cisco": ["cisco"],
    "VMware": ["vmware"],
    "ServiceNow": ["servicenow"],
    "Workday": ["workday"],
    "Atlassian": ["atlassian"],
    "Twilio": ["twilio"],
    "Shopify": ["shopify"],
    "Square": ["square", "block inc"],
    "PayPal": ["paypal"],
    "Intuit": ["intuit"],
    "Zoom": ["zoom"],
    "Dropbox": ["dropbox"],
    "Slack": ["slack"],
    "Figma": ["figma"],
    "Notion": ["notion"],
    "Roblox": ["roblox"],
    "Epic Games": ["epic games"],
    "Riot Games": ["riot games"],
    "Valve": ["valve"],
    "Waymo": ["waymo"],
    "Cruise": ["cruise"],
    "Rivian": ["rivian"],
    "SpaceX": ["spacex"],
    "Anduril": ["anduril"],
    "Scale AI": ["scale ai"],
    "OpenAI": ["openai"],
    "Anthropic": ["anthropic"],
    "Hugging Face": ["hugging face", "huggingface"],
    # India-specific
    "TCS": ["tcs", "tata consultancy"],
    "Infosys": ["infosys"],
    "Wipro": ["wipro"],
    "HCL": ["hcl"],
    "Genpact": ["genpact"],
    "Cognizant": ["cognizant"],
    "Accenture": ["accenture"],
    "Deloitte": ["deloitte"],
    "Flipkart": ["flipkart"],
    "Swiggy": ["swiggy"],
    "Zomato": ["zomato"],
    "PhonePe": ["phonepe"],
    "Paytm": ["paytm"],
    "Razorpay": ["razorpay"],
    "CRED": ["cred"],
    "Myntra": ["myntra"],
    "Ola": ["ola"],
    "Meesho": ["meesho"],
    "Dream11": ["dream11"],
    "Zerodha": ["zerodha"],
    "Freshworks": ["freshworks"],
    "Zoho": ["zoho"],
    "MakeMyTrip": ["makemytrip"],
    "Jio": ["jio", "reliance jio"],
    "Samsung India": ["samsung india"],
    "Directi": ["directi"],
    "Media.net": ["media.net"],
    "BrowserStack": ["browserstack"],
    "Postman": ["postman"],
    "Cure.fit": ["cure.fit", "curefit"],
    "Groww": ["groww"],
    "Navi": ["navi technologies"],
    "upGrad": ["upgrad"],
    "Unacademy": ["unacademy"],
    "BYJU'S": ["byjus", "byju's", "byju"],
    # Consulting
    "McKinsey": ["mckinsey"],
    "BCG": ["bcg", "boston consulting"],
    "Bain": ["bain"],
    "PwC": ["pwc", "pricewaterhouse"],
    "EY": ["ernst young", "ey"],
    "KPMG": ["kpmg"],
    # Additional companies seen in scraped data
    "Tekion": ["tekion"],
    "American Express": ["american express", "amex"],
    "AMD": ["amd"],
    "HashedIn": ["hashedin"],
    "Atlassian": ["atlassian"],
    "BitGo": ["bitgo"],
    "Walmart": ["walmart"],
    "Target": ["target"],
    "eBay": ["ebay"],
    "Yahoo": ["yahoo"],
    "Coupang": ["coupang"],
    "Grab": ["grab"],
    "Gojek": ["gojek"],
    "PhonePay": ["phonepay"],
    "Dunzo": ["dunzo"],
    "Nykaa": ["nykaa"],
    "Urban Company": ["urban company"],
    "Cars24": ["cars24"],
    "Lenskart": ["lenskart"],
    "ShareChat": ["sharechat"],
    "Practo": ["practo"],
    "OYO": ["oyo"],
    "Ola Cabs": ["ola cabs"],
    "Tekion": ["tekion"],
    "Rubrik": ["rubrik"],
    "Nutanix": ["nutanix"],
    "Arista": ["arista"],
    "Pure Storage": ["pure storage"],
    "Cohesity": ["cohesity"],
    "ServiceNow": ["servicenow"],
    "Palo Alto Networks": ["palo alto networks", "palo alto"],
    "CrowdStrike": ["crowdstrike"],
    "Zscaler": ["zscaler"],
    "Cloudera": ["cloudera"],
    "Twitch": ["twitch"],
    "Discord": ["discord"],
    "Canva": ["canva"],
    "Notion": ["notion"],
}

ROUND_TYPES = {
    "online_assessment": ["oa", "online assessment", "hackerrank", "codility", "codesignal",
                          "hackerank", "online test", "coding test", "aptitude test"],
    "phone_screen": ["phone screen", "phone interview", "phone round", "telephonic"],
    "technical": ["technical round", "tech interview", "coding round", "dsa round",
                  "technical interview", "coding interview"],
    "system_design": ["system design", "hld", "lld", "design round", "architecture"],
    "behavioral": ["behavioral", "behaviour", "leadership principles", "bar raiser",
                   "culture fit", "hr behavioral"],
    "onsite": ["onsite", "on-site", "virtual onsite", "final round"],
    "hiring_manager": ["hiring manager", "hm round", "managerial round"],
    "hr": ["hr round", "hr interview", "hr discussion", "hr call"],
    "machine_coding": ["machine coding", "live coding", "pair programming"],
}

ROLE_LEVELS = {
    "intern": ["intern", "internship", "summer intern", "winter intern"],
    "new_grad": ["new grad", "fresh grad", "entry level", "sde1", "sde-1", "sde 1",
                 "sde-i", "l3", "e3", "fresher", "campus hire"],
    "mid": ["sde2", "sde-2", "sde 2", "sde-ii", "l4", "e4", "mid-level", "mid level",
            "2-5 years", "3 yoe", "4 yoe", "5 yoe"],
    "senior": ["senior", "sde3", "sde-3", "sde 3", "sde-iii", "l5", "e5", "staff",
               "senior engineer", "senior developer"],
    "lead": ["lead", "principal", "l6", "e6", "l7", "tech lead", "engineering manager",
             "em round", "director"],
}

TOPICS = {
    "arrays": ["array problems", "arrays", "two pointer", "sliding window", "prefix sum"],
    "strings": ["string problems", "strings", "substring", "palindrome", "anagram"],
    "trees": ["binary tree", "bst", "trie", "binary search tree", "n-ary tree", "tree traversal"],
    "graphs": ["graph problems", "graphs", "dfs", "bfs", "dijkstra", "topological sort",
               "union find", "shortest path"],
    "dp": ["dynamic programming", "memoization", "tabulation", "knapsack", "dp problem",
           "dp approach", "dp solution"],
    "linked_lists": ["linked list", "linkedlist", "doubly linked"],
    "stacks_queues": ["stack", "queue", "monotonic stack", "priority queue", "heap"],
    "sorting": ["sorting", "merge sort", "quick sort", "counting sort", "sorting algorithm"],
    "binary_search": ["binary search", "bisect", "upper bound", "lower bound"],
    "greedy": ["greedy algorithm", "greedy approach"],
    "backtracking": ["backtracking", "recursion", "permutation", "combination"],
    "bit_manipulation": ["bit manipulation", "bitwise", "xor"],
    "math": ["number theory", "gcd", "prime number", "modular arithmetic"],
    "sql": ["sql question", "sql query", "database query", "mysql", "postgresql", "subquery",
            "sql round"],
    "system_design": ["system design", "distributed system", "scalability", "load balancer",
                      "microservice", "database design", "high level design", "low level design"],
    "os": ["operating system", "os concepts", "deadlock", "mutex", "semaphore",
           "virtual memory", "paging"],
    "networking": ["networking", "tcp", "udp", "dns", "rest api", "http protocol"],
    "oops": ["object oriented", "design patterns", "solid principles", "oop concepts"],
    "concurrency": ["concurrency", "multithreading", "thread pool", "parallel programming",
                    "race condition", "synchronization"],
}


class PostTagger:
    """Tags posts with companies, roles, round types, and topics using regex matching."""

    def __init__(self):
        self._company_patterns = self._compile_patterns(
            {name: aliases for name, aliases in KNOWN_COMPANIES.items()}
        )
        self._round_patterns = self._compile_patterns(ROUND_TYPES)
        self._role_patterns = self._compile_patterns(ROLE_LEVELS)
        self._topic_patterns = self._compile_patterns(TOPICS)

    def _compile_patterns(self, mapping):
        """Compile word-boundary regex for each alias."""
        compiled = {}
        for canonical, aliases in mapping.items():
            compiled[canonical] = [
                re.compile(rf'\b{re.escape(a)}\b', re.IGNORECASE)
                for a in aliases
            ]
        return compiled

    def _match_patterns(self, text, patterns, tag_type):
        """Match text against compiled patterns. Returns list of tag dicts."""
        matches = []
        for canonical, regexes in patterns.items():
            for regex in regexes:
                match = regex.search(text)
                if match:
                    matches.append({
                        'name': canonical,
                        'tag_type': tag_type,
                        'tag_value': canonical,
                        'matched_text': match.group(0),
                        'confidence': 1.0,
                    })
                    break  # One match per canonical name is enough
        return matches

    def extract_companies(self, title, content=""):
        """Extract company names from title and content."""
        title_matches = self._match_patterns(title, self._company_patterns, 'company')
        content_matches = self._match_patterns(content, self._company_patterns, 'company')

        # Title matches get higher confidence
        for m in title_matches:
            m['confidence'] = 1.0
        for m in content_matches:
            m['confidence'] = 0.7

        # Merge, preferring title matches
        seen = set()
        result = []
        for m in title_matches + content_matches:
            if m['name'] not in seen:
                seen.add(m['name'])
                result.append(m)

        return result

    def extract_round_types(self, text):
        """Extract interview round types."""
        return self._match_patterns(text, self._round_patterns, 'round_type')

    def extract_roles(self, text):
        """Extract role/seniority levels."""
        return self._match_patterns(text, self._role_patterns, 'role')

    def extract_topics(self, text):
        """Extract technical topics mentioned."""
        return self._match_patterns(text, self._topic_patterns, 'topic')

    def tag_post(self, post):
        """Tag a post dict with companies, round_types, roles, and topics."""
        title = post.get('title', '')
        content = post.get('complete_content', post.get('preview_content', ''))
        combined = f"{title} {content}"

        post['companies'] = self.extract_companies(title, content)
        post['round_types'] = self.extract_round_types(combined)
        post['roles'] = self.extract_roles(combined)
        post['topics'] = self.extract_topics(combined)

        return post
