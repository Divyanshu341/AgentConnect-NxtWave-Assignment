import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
STOP={"the","and","for","with","from","that","this","are","all","you","your","our","has","have","will","was","into","its","on","in","of","to","a","an","is","be"}
SYNONYMS=[{"cashback","cash back","reward","rewards","rebate"},{"payment","payments","upi","transaction","pay","paid"},{"food","restaurant","delivery","meal","grocery"},{"discount","offer","deal","sale","coupon"},{"bank","banking","credit","card","loan","finance"},{"automobile","vehicle","car","bike","motorcycle","auto"},{"shopping","ecommerce","e-commerce","retail","product"}]
def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]+",text.lower()) if len(w)>2 and w not in STOP}
def expanded(text):
    base=tokens(text); result=set(base)
    for group in SYNONYMS:
        words={x for phrase in group for x in phrase.split()}
        if base & words: result.update(words)
    return result
def score_relevance(post_text,tags,interests,subscriptions):
    profile=" ".join(interests+subscriptions)
    if not profile.strip(): return 0.0
    document=" ".join([post_text]+tags)
    try:
        matrix=TfidfVectorizer(ngram_range=(1,2),stop_words="english").fit_transform([document,profile])
        tfidf=float(cosine_similarity(matrix[0:1],matrix[1:2])[0][0])
    except ValueError: tfidf=0.0
    a,b=expanded(document),expanded(profile)
    overlap=len(a&b)/max(1,len(a|b))
    subscription_hit=any(tokens(topic)&a for topic in subscriptions)
    return round(min(.65*tfidf+.25*overlap+(.10 if subscription_hit else 0),1.0),4)
