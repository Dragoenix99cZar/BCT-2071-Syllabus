from pathlib import Path
import re

SOURCE_DIR = "book"
BOOK_PATH = Path(SOURCE_DIR)
INPUT_HTML = BOOK_PATH / "index.html"
OUTPUT_HTML = Path("index.html")


def prefix_relative_url(url: str, prefix: str) -> str:
  if not url or url.startswith(
      ("#", "http://", "https://", "//", "mailto:", "tel:", "data:", "/")
  ):
    return url
  clean_url = url.lstrip("./")
  # Strip accidental 'src/' if a markdown link inside src/README.md pointed to src/...
  if clean_url.startswith("src/"):
    clean_url = clean_url[4:]
  if clean_url.startswith(f"{prefix}/"):
    return clean_url
  return f"{prefix}/{clean_url}"


def main():
  if not INPUT_HTML.exists():
    raise FileNotFoundError(
        f"Could not find {INPUT_HTML}. Run 'mdbook build' first."
    )

  html = INPUT_HTML.read_text(encoding="utf-8")

  # 1. Rewrite all href="..." and src="..." attributes
  def replace_attr(match):
    attr, quote, url = match.group(1), match.group(2), match.group(3)
    return f"{attr}={quote}{prefix_relative_url(url, SOURCE_DIR)}{quote}"

  html = re.sub(r'\b(href|src)=(["\'])(.*?)\2', replace_attr, html)

  # 2. Update path_to_root inside inline scripts (so book.js & searcher.js know assets are in book/)
  html = re.sub(
      r'(\bpath_to_root\s*=\s*)(["\'])(.*?)\2',
      rf'\1\2{SOURCE_DIR}/\2',
      html,
  )

  # 3. Find the hashed searchindex-*.js file inside book/ and preload it directly
  #    This bypasses dynamic path resolution & works on BOTH file:// and GitHub Pages!
  searchindex_files = list(BOOK_PATH.glob("searchindex-*.js"))
  searchindex_tag = ""
  if searchindex_files:
    searchindex_tag = (
        f'<script src="{SOURCE_DIR}/{searchindex_files[0].name}"></script>'
    )

  # 4. Guarantee window.path_to_root is set BEFORE searcher-*.js runs
  head_inject = f"""<script>
    window.path_to_root = "{SOURCE_DIR}/";
    var path_to_root = "{SOURCE_DIR}/";
</script>
{searchindex_tag}
</head>"""

  html = html.replace("</head>", head_inject, 1)

  OUTPUT_HTML.write_text(html, encoding="utf-8")
  print(
      f"Done! Created {OUTPUT_HTML} -> linked {searchindex_files[0].name if searchindex_files else 'assets'}."
  )


if __name__ == "__main__":
  main()
