import json, os, pathlib, re, sys
body = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))["issue"]["body"] or ""
f = {}
for part in re.split(r"^### ", body.replace("\r", ""), flags=re.M)[1:]:
    label, _, value = part.partition("\n")
    value = " ".join(value.split()).replace("|", "-")
    f[label.strip()] = "" if value == "_No response_" else value
title = f.get("العنوان", "").lstrip("# ")
link = f.get("رابط يوتيوب", "")
if not title or not re.search(r"(?:youtu\.be/|[?&]v=|/(?:embed|shorts|live)/)[\w-]{11}(?![\w-])", link):
    sys.exit("العنوان فارغ أو رابط يوتيوب غير صحيح")
line = " | ".join([title, f.get("النوع") or "فيلم", f.get("المدة", ""), link, f.get("القصة", "")])
p = pathlib.Path("videos.txt")
p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + "\n" + line + "\n", encoding="utf-8")
