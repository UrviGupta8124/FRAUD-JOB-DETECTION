# ==========================================
# SERPAPI COMPANY VERIFICATION
# ==========================================
# Uses SerpAPI to search Google and verify companies

from serpapi import GoogleSearch
from dotenv import load_dotenv
import os
import re

load_dotenv()

# SerpAPI Key
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")


def verify_company_with_serpapi(company_name):
    """
    Verify company using SerpAPI (Google Search)
    Checks: Website, LinkedIn, Glassdoor, News
    """
    
    if not company_name or len(company_name.strip()) < 2:
        return {
            'status': 'INVALID INPUT ❌',
            'confidence': 0,
            'reason': 'Company name too short',
            'color': 'gray',
            'details': ['Please enter a valid company name']
        }
    
    # Check for obviously fake patterns
    company_lower = company_name.lower().strip()
    suspicious_patterns = ['xyz', '123', '456', '789', 'fake', 'test', 'demo', 'sample', 'asdf', 'qwerty']
    has_suspicious_pattern = any(pattern in company_lower for pattern in suspicious_patterns)
    
    # Check if name has numbers (unusual for real companies)
    has_numbers = any(char.isdigit() for char in company_name)
    
    # Check for gibberish/random characters (repeating patterns, random consonants)
    def looks_like_gibberish(name):
        name_clean = ''.join(c for c in name if c.isalpha()).lower()
        if len(name_clean) < 3:
            return False
        
        # Check for keyboard patterns
        keyboard_patterns = ['asdf', 'qwer', 'zxcv', 'hjkl', 'uiop', 'jkl', 'asd', 'fgh', 'wert', 'erty', 
                           'dfgh', 'xcvb', 'vbnm', 'yuio', 'sdfg', 'cvbn', 'tyui']
        if any(pattern in name_clean for pattern in keyboard_patterns):
            return True
        
        # Check for repeating patterns (xvxv, abab)
        if len(name_clean) >= 4:
            if name_clean[:2] == name_clean[2:4]:
                return True
            # Check for alternating patterns (xvxv)
            if len(name_clean) >= 4 and name_clean[0] == name_clean[2] and name_clean[1] == name_clean[3]:
                return True
        
        # Check for excessive consonants (no vowels in long names)
        vowels = 'aeiou'
        vowel_count = sum(1 for c in name_clean if c in vowels)
        
        if len(name_clean) >= 4:
            if vowel_count == 0:
                return True
            # Very few vowels (less than 20% in names >4 chars)
            if vowel_count / len(name_clean) < 0.20:
                return True
        
        # Short names (3-5 chars) with unusual patterns
        if 3 <= len(name_clean) <= 5:
            # Check if it's a random mix with no common patterns
            # Most real 4-letter company names have recognizable patterns
            common_endings = ['tech', 'soft', 'corp', 'labs', 'sys', 'net', 'link', 'data', 'info']
            common_starts = ['info', 'tech', 'data', 'soft', 'cyber', 'web', 'net', 'cloud']
            
            has_common_pattern = any(end in name_clean for end in common_endings) or \
                                any(start in name_clean for start in common_starts)
            
            if not has_common_pattern:
                # Check consonant clusters - gibberish often has unusual combinations
                # Real words avoid certain harsh consonant clusters
                harsh_clusters = ['hgj', 'fhg', 'jkg', 'xzv', 'qfg', 'wfg', 'kgj', 'jhg', 'ghj', 
                                'fgj', 'kfg', 'jhf', 'kgh', 'jfg', 'gfh', 'hfb', 'bfh']
                if any(cluster in name_clean for cluster in harsh_clusters):
                    return True
                
                # If very short and has only 0-1 vowels, likely gibberish
                if len(name_clean) == 4 and vowel_count <= 1:
                    # Unless it's a known abbreviation pattern
                    known_patterns = ['ebay', 'etsy', 'asus', 'acer', 'aldi']
                    if name_clean not in known_patterns:
                        return True
        
        # Check for repeating same character (zzz, xxx)
        if len(name_clean) >= 3:
            for i in range(len(name_clean) - 2):
                if name_clean[i] == name_clean[i+1] == name_clean[i+2]:
                    return True
        
        # Check for unlikely letter combinations (no common digraphs/trigraphs)
        # Real words have common letter pairs like 'th', 'er', 'on', 'an', 'in', etc.
        if len(name_clean) >= 4:
            common_pairs = ['th', 'er', 'on', 'an', 'in', 're', 'es', 'te', 'ti', 'or', 'st', 'ar',
                          'en', 'al', 'it', 'is', 'ou', 'se', 'le', 'me', 'de', 'co', 'ro', 'ch',
                          'ca', 'ma', 'la', 'ta', 'ra', 'sa', 'pa', 'li', 'da', 'ha', 'pr', 'tr']
            has_common_pair = any(pair in name_clean for pair in common_pairs)
            if not has_common_pair:
                # No common letter pairs found - very likely gibberish
                return True
        
        return False
    
    is_gibberish = looks_like_gibberish(company_name)
    
    try:
        # Search Google for company
        search_params = {
            "q": f"{company_name} company",
            "api_key": SERPAPI_KEY,
            "num": 10
        }
        
        search = GoogleSearch(search_params)
        results = search.get_dict()
        
        # Analyze results
        organic_results = results.get("organic_results", [])
        
        if not organic_results or len(organic_results) < 3:
            # Very few or no results
            return {
                'status': 'SUSPICIOUS 🚨',
                'confidence': 85,
                'reason': 'Company not found online - likely fake',
                'color': 'red',
                'details': [
                    f'🚨 Only {len(organic_results)} search result(s)',
                    '🚨 Company has no significant online presence',
                    '🚨 Cannot verify company legitimacy',
                    '',
                    '⚠️ HIGH RISK - DO NOT PROCEED',
                    '⚠️ Likely a fake or shell company',
                    '',
                    '🚫 DO NOT share documents',
                    '🚫 DO NOT pay any fees',
                    '🚫 DO NOT provide personal information',
                    '',
                    '✅ For legitimate jobs:',
                    '  • Company should have strong online presence',
                    '  • Multiple verified sources (LinkedIn, website)',
                    '  • News articles and reviews',
                    '  • Professional contact methods'
                ]
            }
        
        # Check indicators
        indicators = {
            'official_website': False,
            'linkedin': False,
            'wikipedia': False,
            'glassdoor': False,
            'news': False,
            'domain_match': False,
            'trusted_domains': False
        }
        
        # List of well-known trusted companies
        well_known_companies = [
            'google', 'microsoft', 'amazon', 'apple', 'facebook', 'meta', 'netflix', 'tesla',
            'tcs', 'infosys', 'wipro', 'hcl', 'tech mahindra', 'accenture', 'capgemini', 
            'ibm', 'oracle', 'adobe', 'salesforce', 'intel', 'nvidia', 'dell', 'hp',
            'deloitte', 'pwc', 'ey', 'kpmg', 'cognizant', 'ltimindtree', 'persistent',
            'reliance', 'tata', 'birla', 'flipkart', 'ola', 'uber', 'swiggy', 'zomato',
            'paytm', 'phonepe', 'razorpay', 'freshworks', 'zoho', 'byju', 'oyo',
            'walmart', 'samsung', 'sony', 'lg', 'nokia', 'ericsson', 'cisco', 'vmware'
        ]
        
        company_lower = company_name.lower().strip()
        is_well_known = any(known in company_lower for known in well_known_companies)
        
        urls = []
        titles = []
        
        for result in organic_results[:10]:
            link = result.get('link', '').lower()
            title = result.get('title', '').lower()
            snippet = result.get('snippet', '').lower()
            
            urls.append(link)
            titles.append(title)
            
            # Check LinkedIn
            if 'linkedin.com/company' in link:
                indicators['linkedin'] = True
            
            # Check Wikipedia
            if 'wikipedia.org' in link:
                indicators['wikipedia'] = True
            
            # Check Glassdoor
            if 'glassdoor.co' in link or 'glassdoor.com' in link or 'ambitionbox.com' in link:
                indicators['glassdoor'] = True
            
            # Check news
            if any(news_site in link for news_site in ['news', 'times', 'hindu', 'economic', 'business', 'forbes', 'reuters', 'bloomberg', 'cnbc']):
                indicators['news'] = True
            
            # Check trusted domains
            trusted_domains = ['.com', '.in', '.co.in', '.org', '.net', '.io']
            untrusted_patterns = ['gmail', 'yahoo', 'hotmail', 'outlook']
            
            if any(domain in link for domain in trusted_domains):
                if not any(pattern in link for pattern in untrusted_patterns):
                    indicators['trusted_domains'] = True
            
            # Check if company name is in domain or title
            company_words = company_lower.split()
            main_word = max(company_words, key=len) if company_words else company_lower
            
            if len(main_word) >= 3:
                # More flexible matching
                if main_word in link or main_word in title:
                    indicators['official_website'] = True
                    indicators['domain_match'] = True
        
        # Well-known company boost
        if is_well_known:
            indicators['official_website'] = True
            indicators['domain_match'] = True
        
        # Calculate score
        score = sum(indicators.values())
        max_score = len(indicators)
        
        # Get top result details
        top_result = organic_results[0] if organic_results else {}
        top_link = top_result.get('link', '')
        top_title = top_result.get('title', '')
        
        # Decision logic - Strict for gibberish/suspicious patterns
        
        # Check for obvious fakes/gibberish first - HIGHEST PRIORITY
        if (is_gibberish or has_suspicious_pattern) and not is_well_known:
            # Gibberish names are ALWAYS suspicious regardless of search results
            status = 'SUSPICIOUS 🚨'
            confidence = 95
            reason = 'Random/gibberish company name detected - likely fake'
            color = 'red'
            details = [
                '🚨 FAKE/RANDOM company name detected',
                '🚨 Contains gibberish, keyboard patterns, or random characters',
                f'🚨 Search results found: {len(organic_results)} (irrelevant - name is fake)',
                f'🚨 Verification score: {score}/{max_score}',
                '',
                '⚠️ EXTREMELY HIGH RISK',
                '⚠️ This is NOT a real company name',
                '⚠️ Random character combinations like "hfbhf", "xvxvxd", "asdfgh"',
                '',
                '🚫 DO NOT PROCEED under any circumstances',
                '🚫 100% SCAM - No legitimate company uses such names',
                '🚫 DO NOT share ANY personal information',
                '🚫 DO NOT pay ANY fees',
                '🚫 REPORT this as fraud immediately',
                '',
                '✅ Real companies have:',
                '  • Meaningful, professional names',
                '  • Proper pronunciation and spelling',
                '  • Established brand identity',
                '  • NOT random keyboard characters',
                '',
                '💡 Examples of real vs fake:',
                '  ✅ Real: "Infosys", "Google", "TCS", "Microsoft"',
                '  🚨 Fake: "xvxvxd", "hfbhf", "asdfgh", "qwerty123"'
            ]
        elif has_numbers and not is_well_known:
            # Company names with numbers (unless well-known like 3M, etc.)
            if score < 5:  # Unless VERY strong presence
                status = 'SUSPICIOUS 🚨'
                confidence = 80
                reason = 'Suspicious company name with numbers - verify carefully'
                color = 'red'
                details = [
                    '🚨 Suspicious company name pattern',
                    '🚨 Contains numbers (unusual for most companies)',
                    f'🚨 Verification score: {score}/{max_score}',
                    f'🚨 Search results: {len(organic_results)}',
                    '',
                    '⚠️ HIGH RISK - Needs thorough verification',
                    '',
                    '🔍 REQUIRED verification:',
                    '  • Check company registration (MCA)',
                    '  • Verify office address on Google Maps',
                    '  • Call and confirm with HR',
                    '  • Check LinkedIn for real employees',
                    '',
                    '🚫 DO NOT pay fees until fully verified'
                ]
            else:
                status = 'VERIFY CAREFULLY ⚠️'
                confidence = 70
                reason = 'Unusual name pattern - verify independently'
                color = 'orange'
                details = [
                    '⚠️ Unusual company name pattern',
                    f'✅ Has strong online presence (score: {score}/{max_score})',
                    '',
                    '🔍 Verify independently before proceeding'
                ]
        elif score >= 3 or is_well_known:
            # Strong/known company
            status = 'LEGITIMATE ✅'
            confidence = 90 if is_well_known else (80 + (score * 2))
            reason = 'Verified online presence' if is_well_known else 'Strong online presence verified'
            color = 'green'
            details = [
                f'✅ Found {len(organic_results)} Google results',
                f'✅ Verification score: {score}/{max_score}',
                '✅ Company appears legitimate'
            ]
            
            if is_well_known:
                details.insert(0, '✅ Well-known established company')
            
            if indicators['linkedin']:
                details.append('✅ LinkedIn company page exists')
            if indicators['glassdoor']:
                details.append('✅ Employee reviews available')
            if indicators['wikipedia']:
                details.append('✅ Wikipedia page exists')
            if indicators['official_website']:
                details.append(f'✅ Official website found')
            if indicators['news']:
                details.append('✅ Found in news articles')
            if indicators['trusted_domains']:
                details.append('✅ Has professional domain')
            
            details.append('✅ Safe to proceed with normal verification')
        
        elif score >= 1:
            # Some presence - likely legitimate but verify
            status = 'LIKELY LEGITIMATE ⚠️'
            confidence = 55 + (score * 10)
            reason = 'Some online presence found - verify further'
            color = 'orange'
            details = [
                f'⚠️ Found {len(organic_results)} Google results',
                f'⚠️ Verification score: {score}/{max_score}',
                '⚠️ Company has some online presence',
                '⚠️ Could be small/startup company or subsidiary'
            ]
            
            if indicators['linkedin']:
                details.append('✅ LinkedIn page found')
            if indicators['glassdoor']:
                details.append('✅ Reviews found')
            if indicators['trusted_domains']:
                details.append('✅ Professional domain exists')
            
            details.extend([
                '',
                '🔍 Recommended actions:',
                '  • Visit official website',
                '  • Verify office address on Google Maps',
                '  • Check employee profiles on LinkedIn',
                '  • Look for company registration details',
                '⚠️ Do NOT pay fees until verified'
            ])
        
        else:
            # Weak/no presence - high risk
            status = 'SUSPICIOUS 🚨'
            confidence = 70
            reason = 'Very limited online presence - HIGH RISK'
            color = 'red'
            details = [
                f'🚨 Only {len(organic_results)} result(s) found',
                f'🚨 Verification score: {score}/{max_score}',
                '🚨 Extremely limited online presence',
                '🚨 No LinkedIn, Glassdoor, or verified presence',
                '',
                '⚠️ HIGH RISK indicators:',
                '  • No professional online presence',
                '  • Cannot verify company existence',
                '  • May be fake or shell company',
                '',
                '🔍 REQUIRED verification steps:',
                '  1. Search company on Google yourself',
                '  2. Call and verify physical office',
                '  3. Check MCA company registration',
                '  4. Ask for GST/PAN documents',
                '  5. Verify HR contact on LinkedIn',
                '',
                '🚫 DO NOT proceed without verification',
                '🚫 DO NOT share documents or pay fees',
                '🚫 Report if job offer seems suspicious'
            ]
        
        # Build verification sources with actual links - IMPROVED
        sources = []
        source_links = {}
        
        # Priority order for extraction
        linkedin_link = None
        glassdoor_link = None
        official_site = None
        news_link = None
        wikipedia_link = None
        
        # Extract links with better filtering
        for result in organic_results[:15]:
            link = result.get('link', '').lower()
            title = result.get('title', '').lower()
            
            # LinkedIn - company pages only
            if 'linkedin.com/company' in link and not linkedin_link:
                linkedin_link = result.get('link', '')
            
            # Glassdoor
            elif ('glassdoor.co' in link or 'glassdoor.com' in link) and 'company' in link and not glassdoor_link:
                glassdoor_link = result.get('link', '')
            
            # Wikipedia
            elif 'wikipedia.org' in link and not wikipedia_link:
                wikipedia_link = result.get('link', '')
            
            # News articles
            elif any(news_site in link for news_site in ['bbc.com', 'reuters.com', 'bloomberg.com', 'cnbc.com', 'forbes.com', 'businessinsider.com', 'techcrunch.com', 'venturebeat.com']) and not news_link:
                news_link = result.get('link', '')
            
            # Official website - exclude job sites and directories
            elif not official_site:
                exclude_domains = ['indeed.com', 'linkedin.com', 'glassdoor', 'ambitionbox', 'monster.com', 'naukri.com', 'google.com', 'bing.com', 'wikipedia.org', 'news', 'crunchbase', 'bloomberg', 'reuters']
                
                is_excluded = any(excluded in link for excluded in exclude_domains)
                
                if not is_excluded:
                    # Check if company name appears in domain
                    company_domain_part = company_name.lower().split()[0]
                    if len(company_domain_part) >= 3 and company_domain_part in link:
                        official_site = result.get('link', '')
        
        # Add extracted links to sources
        if official_site:
            sources.append('Official Website')
            source_links['Official Website'] = official_site
        
        if linkedin_link:
            sources.append('LinkedIn Company')
            source_links['LinkedIn Company'] = linkedin_link
        
        if glassdoor_link:
            sources.append('Glassdoor')
            source_links['Glassdoor'] = glassdoor_link
        
        if wikipedia_link:
            sources.append('Wikipedia')
            source_links['Wikipedia'] = wikipedia_link
        
        if news_link:
            sources.append('News Articles')
            source_links['News Articles'] = news_link
        
        # If no sources found, get first few non-excluded results
        if not sources:
            exclude_domains = ['indeed.com', 'linkedin.com', 'glassdoor', 'ambitionbox', 'monster.com', 'naukri.com']
            count = 0
            for result in organic_results[:10]:
                if count >= 3:
                    break
                link = result.get('link', '')
                title = result.get('title', '')
                is_excluded = any(excluded in link.lower() for excluded in exclude_domains)
                
                if not is_excluded and link:
                    sources.append(f'Result {count+1}')
                    source_links[f'Result {count+1}'] = link
                    count += 1
        
        return {
            'status': status,
            'confidence': min(confidence, 95),
            'reason': reason,
            'color': color,
            'details': details,
            'verification_sources': sources,
            'source_links': source_links,
            'search_results_count': len(organic_results),
            'all_results': [(r.get('title', ''), r.get('link', '')) for r in organic_results[:8] if not any(excluded in r.get('link', '').lower() for excluded in ['indeed.com', 'naukri.com', 'monster.com', 'glassdoor.com'])],
            'top_result': top_title,
            'top_link': top_link,
            'source': 'SerpAPI (Google Search)'
        }
    
    except Exception as e:
        # API error or limit exceeded
        return {
            'status': 'API ERROR ⚠️',
            'confidence': 0,
            'reason': f'SerpAPI error: {str(e)}',
            'color': 'gray',
            'details': [
                '⚠️ Unable to verify via SerpAPI',
                f'⚠️ Error: {str(e)}',
                '⚠️ Possible reasons:',
                '  • API quota exceeded (100 searches/month)',
                '  • Network connection issue',
                '  • Invalid API key',
                '',
                '💡 Fallback to manual verification:',
                '  • Search company on Google directly',
                '  • Check LinkedIn company page',
                '  • Check Glassdoor reviews',
                '  • Verify on MCA database (India)'
            ],
            'verification_sources': [],
            'source': 'Error'
        }


def get_verification_tips():
    """Return general verification tips"""
    return [
        "🔍 **Official Website**: Legitimate companies have professional websites",
        "🏢 **Physical Office**: Verify address on Google Maps Street View",
        "💼 **LinkedIn**: Real companies have verified company pages with employees",
        "⭐ **Glassdoor/AmbitionBox**: Check employee reviews and company ratings",
        "📄 **MCA Database**: Search on www.mca.gov.in for Indian registered companies",
        "📧 **Email Domain**: Real companies use official domains (not @gmail.com)",
        "📞 **Phone Number**: Verify contact matches company website",
        "🚫 **No Upfront Fees**: Legitimate companies NEVER ask for registration/training fees",
        "👥 **Interview Process**: Real companies have proper technical/HR interview rounds",
        "🆔 **Offer Letter**: Should have company letterhead, HR signature, and office address",
        "📱 **Social Media**: Check official Facebook, Twitter, Instagram pages",
        "📰 **Google News**: Search for company in news articles",
        "🏦 **Bank Details**: Verify company bank account (not personal accounts)",
        "⚖️ **Registration**: Ask for GST number, PAN, and company registration certificate"
    ]
