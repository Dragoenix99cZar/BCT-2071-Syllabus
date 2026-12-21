from pathlib import Path
import re

SOURCE_DIR = "book"
INPUT_HTML = Path(SOURCE_DIR) / "index.html"
OUTPUT_HTML = Path("index.html")


def prefix_relative_url(url: str, prefix: str) -> str:
  # Ignore empty URLs, anchors (#...), external links, protocol-relative, data URIs, or root-absolute paths
  if not url or url.startswith(
      ("#", "http://", "https://", "//", "mailto:", "tel:", "data:", "/")
  ):
    return url
  return f"{prefix}/{url.lstrip('./')}"


def main():
  if not INPUT_HTML.exists():
    raise FileNotFoundError(
        f"Could not find {INPUT_HTML}. Run 'mdbook build' first."
    )

  html = INPUT_HTML.read_text(encoding="utf-8")

  # 1. Rewrite href="..." and src="..." attributes (CSS, JS, favicons, images, chapter links)
  def replace_attr(match):
    attr = match.group(1)
    quote = match.group(2)
    url = match.group(3)
    new_url = prefix_relative_url(url, SOURCE_DIR)
    return f"{attr}={quote}{new_url}{quote}"

  html = re.sub(r'\b(href|src)=(["\'])(.*?)\2', replace_attr, html)

  # 2. Rewrite mdBook's internal path_to_root JS variable so search & dynamic assets resolve inside book/
  html = re.sub(
      r'(const|var|let)\s+path_to_root\s*=\s*(["\'])(.*?)\2',
      rf'\1 path_to_root = \2{SOURCE_DIR}/\2',
      html,
  )

  # 3. Inject a <base> fallback or update relative references in inline scripts if needed
  OUTPUT_HTML.write_text(html, encoding="utf-8")
  print(f"Successfully exported {OUTPUT_HTML} with assets linked to '{SOURCE_DIR}/'.")


if __name__ == "__main__":
  main()
