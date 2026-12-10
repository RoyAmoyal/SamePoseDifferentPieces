"""Build index.html for the project page.

Tables are read from the arXiv LaTeX source (paper_arxiv/sec/4_experiments.tex) so that every
number on the page matches the paper. The qualitative figures are split by tools/crop_qual.py. Re-run after editing the paper or this template:
    python3 tools/build_page.py
"""
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAPER = os.path.join(os.path.dirname(ROOT), "paper_arxiv")

# ---------------------------------------------------------------- links (fill in when available)
ARXIV_URL = "https://arxiv.org/pdf/2612.14494"
CODE_URL = ""      # e.g. "https://github.com/RoyAmoyal/<repo>"
DEMO_URL = ""      # interactive demo, when available
AUTHORS = [        # (name, url, affiliation numbers, note marker)
    ("Roy Amoyal", "https://royamoyal.github.io/", "1,2", "*"),
    ("Ianir Ideses", "https://scholar.google.com/citations?user=uOzy7KgAAAAJ&hl=en", "1", ""),
    ("Sagie Benaim", "https://sagiebenaim.github.io/", "1,3", ""),
    ("Tal Darom", "https://scholar.google.com/citations?user=O2Qr098AAAAJ&hl=en", "1", ""),
]
AFFILIATIONS = ["Amazon Prime Video", "Ben-Gurion University of the Negev",
                "The Hebrew University of Jerusalem"]
TITLE_MAIN = "Same Pose, Different Pieces"
TITLE_SUB = ("Aligning and Canonicalizing Partial Point Clouds Across Object Categories "
             "via Semantically Guided SO(3)-Equivariant Pooling")
BIBTEX = """@article{amoyal2026samepose,
  title   = {Same Pose, Different Pieces: Aligning and Canonicalizing Partial Point Clouds
             Across Object Categories via Semantically Guided SO(3)-Equivariant Pooling},
  author  = {Amoyal, Roy and Ideses, Ianir and Benaim, Sagie and Darom, Tal},
  journal = {arXiv preprint arXiv:2612.14494},
  year    = {2026}
}"""


def table_rows(label):
    """Rows of the tabular after \\label{label}: list of (name, [cells], bold_flags)."""
    src = open(os.path.join(PAPER, "sec", "4_experiments.tex")).read()
    i = src.index("\\label{%s}" % label)
    body = src[i:src.index("\\end{tabular}", i)]
    rows = []
    for line in body.split("\n"):
        line = line.strip()
        if "&" not in line or line.startswith(("Method", "&", "Configuration")):
            if line.startswith("\\multicolumn") and "emph" in line:
                g = re.search(r"\\emph\{([^}]*)\}", line).group(1)
                rows.append(("__group__", g, None))
            continue
        cells = [c.strip() for c in line.rstrip("\\").rstrip().rstrip("\\").split("&")]
        name = cells[0]
        name = re.sub(r"~?\\cite\{[^}]*\}", "", name)
        name = name.replace("$^\\dagger$", "<sup>&dagger;</sup>").replace("$^{\\diamond}$", "<sup>&loz;</sup>")
        vals, bold = [], []
        for c in cells[1:]:
            b = c.startswith("\\textbf{")
            vals.append(re.sub(r"\\textbf\{([^}]*)\}", r"\1", c))
            bold.append(b)
        rows.append((name, vals, bold))
    return rows


def html_table(label, col_groups, caption):
    rows = table_rows(label)
    ncol = sum(len(g[1]) for g in col_groups)
    h = ['<div class="table-wrap"><table class="results">']
    h.append("<thead><tr><th></th>" + "".join(
        '<th colspan="%d" class="grp">%s</th>' % (len(cols), name) for name, cols in col_groups) + "</tr>")
    h.append("<tr><th>Method</th>" + "".join(
        "<th>%s</th>" % c for _, cols in col_groups for c in cols) + "</tr></thead><tbody>")
    for name, vals, bold in rows:
        if name == "__group__":
            h.append('<tr class="group"><td colspan="%d">%s</td></tr>' % (ncol + 1, html.escape(vals)))
            continue
        ours = name.lower().startswith("ours")
        tds = "".join('<td%s>%s</td>' % (' class="best"' if b else "", v) for v, b in zip(vals, bold))
        h.append('<tr%s><td class="name">%s</td>%s</tr>' % (' class="ours"' if ours else "", name, tds))
    h.append("</tbody></table></div>")
    h.append('<p class="caption">%s</p>' % caption)
    return "\n".join(h)


MAIN_COLS = [("Complete objects", ["Med.&darr;", "@5&uarr;", "@15&uarr;"]),
             ("Partial observations", ["Med.&darr;", "@5&uarr;", "@15&uarr;"])]
CAPTION_MAIN = ("Macro median rotation error (&deg;) and accuracy within 5&deg; / 15&deg; (%), "
                "over 11 ShapeNet categories. (a) pairwise registration, relative rotation error; "
                "(b) canonicalization, absolute pose error. <sup>&dagger;</sup>One model per category, "
                "calibrated on held-out data. <sup>&loz;</sup>Requires the ground-truth category label.")


def button(label, url, icon):
    if url:
        return '<a class="btn" href="%s" target="_blank" rel="noopener">%s<span>%s</span></a>' % (url, icon, label)
    return '<span class="btn disabled" title="Coming soon">%s<span>%s (soon)</span></span>' % (icon, label)


ICON_PAPER = '<svg viewBox="0 0 24 24"><path d="M6 2h9l5 5v15H6z M14 2v6h6" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
ICON_CODE = '<svg viewBox="0 0 24 24"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
ICON_DEMO = '<svg viewBox="0 0 24 24"><path d="M12 2l9 5v10l-9 5-9-5V7z M12 12l9-5 M12 12v10 M12 12L3 7" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
ICON_BIB = '<svg viewBox="0 0 24 24"><path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z M5 17a3 3 0 0 1 3-3h11" fill="none" stroke="currentColor" stroke-width="2"/></svg>'


def authors_html():
    a = []
    for name, url, aff, note in AUTHORS:
        n = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, name) if url else name
        a.append('<span class="author">%s<sup>%s%s</sup></span>' % (n, note, aff))
    affs = "".join('<span class="aff"><sup>%d</sup>%s</span>' % (i + 1, x) for i, x in enumerate(AFFILIATIONS))
    return ('<div class="authors">%s</div><div class="affs">%s</div>'
            '<div class="note"><sup>*</sup>Work was done during an internship at Amazon.</div>') % ("".join(a), affs)


def crosscat_grid():
    cells = [("Canonical, zero-shot", "canonical_zs"), ("Pairwise, same-category training", "pairwise_zs"),
             ("Pairwise, mixed-category training", "pairwise_trained")]
    out = ['<div class="heat-grid"><div></div><div class="hhead">Complete objects</div><div class="hhead">Partial observations</div>']
    for title, key in cells:
        out.append('<div class="hrow">%s</div>' % title)
        for reg in ("full", "partial"):
            out.append('<img loading="lazy" src="static/images/crosscat_%s_%s.png" alt="%s, %s">' % (key, reg, title, reg))
    out.append("</div>")
    out.append('<img class="colorbar" loading="lazy" src="static/images/crosscat_colorbar.png" alt="colour scale">')
    return "\n".join(out)


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE_MAIN__: __TITLE_SUB__</title>
<meta name="description" content="Geometry-only, correspondence-free rotation alignment and canonicalization of partial point clouds across object instances and categories.">
<meta property="og:title" content="__TITLE_MAIN__">
<meta property="og:description" content="__TITLE_SUB__">
<meta property="og:image" content="static/images/teaser.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="static/css/style.css">
</head>
<body>
<nav class="logobar">
  <div class="lb-left">
    <img src="static/images/logo_amazon_science.svg" alt="Amazon Science" class="logo-as">
    <img src="static/images/logo_prime_video.png" alt="Amazon Prime Video" class="logo-pv">
  </div>
  <div class="lb-right">
    <img src="static/images/logo_bgu.png" alt="Ben-Gurion University of the Negev" class="logo-bgu">
    <span class="uni"><img src="static/images/logo_huji.png" alt=""><span>The Hebrew University<br>of Jerusalem</span></span>
  </div>
</nav>
<header class="hero">
  <h1><span class="t1">__TITLE_MAIN__</span><span class="t2">__TITLE_SUB__</span></h1>
  __AUTHORS__
  <div class="buttons">
    __BTN_PAPER__
    __BTN_CODE__
    __BTN_DEMO__
    <a class="btn" href="#bibtex">__ICON_BIB__<span>BibTeX</span></a>
  </div>
</header>

<main>
<section class="teaser">
  <div class="teaser-labels"><span>Unaligned complete shapes</span><span>Aligned complete shapes</span><span>Unaligned partial shapes</span><span>Aligned partial shapes</span></div>
  <img src="static/images/teaser.png" alt="Teaser: unaligned and aligned complete and partial shapes of different instances and categories">
  <p class="caption">Cross-instance and cross-category alignment of complete and partial shapes, under low and zero overlap.
  Aligned objects are coloured by the semantic features our method predicts from geometry alone; for partial shapes, the
  aligned complete object is shown with only the observed part coloured.</p>
</section>

<section>
  <h2>Overview</h2>
  <p class="abstract">Most 3D registration methods assume both point clouds come from the same object. We align
  <b><i>different</i></b> objects, within and across categories, even when the observations are partial and share
  little or no visible structure. Our method works over the full SO(3) rotation space from geometry alone, with no
  overlapping regions or point correspondences, and also places single objects in a shared canonical frame.</p>
  <div class="stats">
    <div><b>123.5&deg; &rarr; 8.2&deg;</b><span>partial-to-partial pairwise error vs. EquivReg (ShapeNet)</span></div>
    <div><b>3.4&deg;</b><span>canonicalization of partial observations, one model for all categories</span></div>
    <div><b>55</b><span>cross-category combinations aligned directly (2.4&deg; complete, 9.9&deg; partial)</span></div>
    <div><b>0</b><span>correspondences, overlap, or category labels required</span></div>
  </div>
</section>

<section>
  <h2>Method</h2>
  <p>Aligning two <em>different</em> objects needs two things: knowing <em>what</em> is observed, and knowing <em>how</em>
  it is oriented. A frozen 3D semantic predictor (Point Transformer V3), distilled from multi-view DINOv2 features and
  trained under arbitrary rotations and partial views, infers approximately rotation-invariant descriptors from
  coordinates alone, with no images at test time.</p>
  <figure><img loading="lazy" src="static/images/semantic_predictor.png" alt="3D semantic predictor" class="narrow"></figure>
  <p>An SO(3)-equivariant Vector-Neuron encoder extracts orientation-aware features. <b>Semantically guided equivariant
  pooling</b> weights each point by its semantics, per channel, producing a global representation that remains
  equivariant. A closed-form Kabsch&ndash;Umeyama solver then recovers the rotation, either
  <b>between two observations</b> (pairwise) or <b>against a learnable canonical feature reference F*</b> shared across
  all objects and categories (canonical), with no correspondences, iterations or pose-regression head.</p>
  <figure class="wide"><a href="static/images/method.png" target="_blank" rel="noopener" title="Open full resolution"><img loading="lazy" src="static/images/method.png" alt="SGE encoder, pairwise and canonical variants"></a>
  <figcaption>SGE encoder (left), pairwise (middle) and canonical (right) variants. Click to enlarge.</figcaption></figure>
</section>

<section>
  <h2>Qualitative results</h2>
  <h3>Pairwise registration of partial observations of different instances</h3>
  <p class="subnote">In every row, the source and the target are single-view partial observations of <b>two different objects</b> from the same category, each under its own random rotation.</p>
  <figure class="qual"><div class="qual-head"><span></span><span>Source</span><span>Target</span><span>Ground truth</span><span><b>Ours</b></span><span>EquivReg</span><span>BUFFER-X</span><span>RAP</span></div><img loading="lazy" src="static/images/qual_pairwise_main.png" alt="Qualitative pairwise registration, ours vs. competitors"><details class="more"><summary>Show all 11 categories</summary><img loading="lazy" src="static/images/qual_pairwise_more.png" alt="Qualitative pairwise registration, remaining categories"></details><figcaption>One test pair per category (source and target are different instances). Numbers are relative rotation errors (green: &lt;15&deg;, red: &ge;15&deg;).</figcaption></figure>
  <h3>Canonicalization of partial observations</h3>
  <figure class="qual"><div class="qual-head"><span></span><span>Input</span><span>Ground truth</span><span><b>Ours</b></span><span>SE3-Pose</span><span>HS-Pose</span><span>CHOIR</span><span>SE(3)-eSCOPE</span></div><img loading="lazy" src="static/images/qual_canonical_main.png" alt="Qualitative canonicalization, ours vs. competitors"><details class="more"><summary>Show all 11 categories</summary><img loading="lazy" src="static/images/qual_canonical_more.png" alt="Qualitative canonicalization, remaining categories"></details><figcaption>One test observation per category. Numbers are absolute pose errors (green: &lt;15&deg;, red: &ge;15&deg;).</figcaption></figure>
</section>

<section>
  <h2>Robustness to viewpoint separation</h2>
  <p>The same 959 cross-instance pairs are re-rendered with an increasing angle between the two cameras, up to
  opposite views that share almost no visible surface. Median error and accuracy stay nearly constant.</p>
  <figure><img loading="lazy" src="static/images/viewpoint_sweep.png" alt="Error vs. viewpoint separation" class="narrow"></figure>
  <figure class="stack"><img loading="lazy" src="static/images/viewpoint_examples_car.png" alt="Viewpoint sweep examples, car">
  <img loading="lazy" src="static/images/viewpoint_examples_airplane.png" alt="Viewpoint sweep examples, airplane"></figure>
</section>

<section>
  <h2>Cross-category alignment</h2>
  <p>Over 5,500 pairs from all 55 combinations of the 11 categories: the canonical model transfers across categories
  by design, and a single pairwise model trained on mixed-category pairs aligns different categories directly,
  at little cost on same-category pairs.</p>
  <h3>Median error for every pair of categories</h3>
  __CROSSCAT_GRID__
</section>

<section id="quantitative">
  <h2>Quantitative results</h2>
  <h3>Cross-instance alignment on ShapeNet</h3>
  <p>Registration methods built on correspondences fail when the two inputs are different instances, and the
  equivariant baseline collapses on partial views. Semantic guidance is what makes partial-to-partial alignment work.</p>
  __TABLE_MAIN__
  <h3>Cross-category alignment</h3>
  __TABLE_CROSSCAT__
  <h3>Zero-shot transfer to real scans</h3>
  <p>Models trained only on ShapeNet are evaluated, without fine-tuning, on OmniObject3D real scans
  (850 cross-instance pairs, seven categories).</p>
  __TABLE_OMNI__
</section>

<section id="bibtex">
  <h2>BibTeX</h2>
  <div class="bib"><button id="copy" type="button">Copy</button><pre><code id="bibcode">__BIBTEX__</code></pre></div>
</section>
</main>

<footer>
  <p>Website source available on GitHub. Page layout inspired by the
  <a href="https://bgu-cs-vil.github.io/SemGeo-Gen/">SemGeo-Gen</a> and
  <a href="https://bgu-cs-vil.github.io/GSA-project/">GSA</a> project pages.</p>
</footer>
<script>
document.getElementById('copy').addEventListener('click', function () {
  navigator.clipboard.writeText(document.getElementById('bibcode').innerText).then(() => {
    this.textContent = 'Copied'; setTimeout(() => this.textContent = 'Copy', 1500);
  });
});
</script>
</body>
</html>
"""


def main():
    page = PAGE
    rep = {
        "__TITLE_MAIN__": TITLE_MAIN, "__TITLE_SUB__": TITLE_SUB,
        "__AUTHORS__": authors_html(),
        "__BTN_PAPER__": button("arXiv", ARXIV_URL, ICON_PAPER),
        "__BTN_DEMO__": button("Demo", DEMO_URL, ICON_DEMO),
        "__BTN_CODE__": button("Code", CODE_URL, ICON_CODE),
        "__ICON_BIB__": ICON_BIB,
        "__TABLE_MAIN__": html_table("tab:main_results", MAIN_COLS, CAPTION_MAIN),
        "__TABLE_OMNI__": html_table("tab:omni_main", [("Complete scans", MAIN_COLS[0][1]),
                                                       ("Partial scans", MAIN_COLS[1][1])],
                                     "Same metrics as above. All canonicalization methods, including ours, are "
                                     "calibrated with one rotation per category estimated on held-out objects."),
        "__TABLE_CROSSCAT__": html_table("tab:crosscat", MAIN_COLS,
                                         "Relative rotation error, macro over the 55 category pairs (cross-category) "
                                         "or the 11 categories (same-category). Canonical relative rotations are "
                                         "composed from per-object poses."),
        "__CROSSCAT_GRID__": crosscat_grid(),
        "__BIBTEX__": html.escape(BIBTEX),
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    assert "__" not in re.sub(r"<[^>]*>", "", page).replace("__init__", ""), "unfilled placeholder"
    open(os.path.join(ROOT, "index.html"), "w").write(page)
    print("wrote", os.path.join(ROOT, "index.html"))


if __name__ == "__main__":
    main()
