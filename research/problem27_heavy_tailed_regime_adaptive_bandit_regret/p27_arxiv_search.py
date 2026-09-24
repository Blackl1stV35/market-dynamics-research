"""Literature helper for problem 27: query the arXiv API (https://export.arxiv.org/api/query) and print
date / id / title / authors for each hit.  Usage: python p27_arxiv_search.py "<arxiv query>" [max_results]
No result is trusted from memory: every byline quoted in the note was read off this API output."""
import sys, re, urllib.request, urllib.parse, time

def search(q, n=20, sort="relevance"):
    qq = urllib.parse.quote(q, safe=':+()"').replace("%20", "+")
    url = ("https://export.arxiv.org/api/query?search_query=%s&max_results=%d&sortBy=%s&sortOrder=descending"
           % (qq, n, sort))
    import subprocess
    t = ""
    for attempt in range(6):          # arXiv throttles to ~1 request / 3 s and answers 429 otherwise
        time.sleep(4 + 12 * attempt)
        t = subprocess.run(["curl", "-s", "-L", "-m", "60", "-A", "Mozilla/5.0", url], capture_output=True).stdout.decode("utf8", "replace")
        if "<feed" in t:
            break
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", t, re.S):
        i = re.search(r"<id>(.*?)</id>", e).group(1)
        ti = re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S).group(1))
        au = ", ".join(re.findall(r"<name>(.*?)</name>", e))
        pu = re.search(r"<published>(.*?)</published>", e).group(1)[:10]
        ab = re.sub(r"\s+", " ", re.search(r"<summary>(.*?)</summary>", e, re.S).group(1))
        out.append((pu, i, ti, au, ab))
    return out

if __name__ == "__main__":
    q = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    show_abs = len(sys.argv) > 3 and sys.argv[3] == "abs"
    for pu, i, ti, au, ab in search(q, n):
        print(pu, i.replace("http://arxiv.org/abs/", ""), "|", ti, "|", au)
        if show_abs:
            print("    ", ab)
