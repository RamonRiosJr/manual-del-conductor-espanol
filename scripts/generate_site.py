import html
import json
import math
import os
import urllib.parse
import urllib.request

REPO_DIR = r"C:\Users\localadmin\OneDrive - Coqui Cloud\Documents\GitHub\manual-del-conductor-espanol"
DOCS_DIR = os.path.join(REPO_DIR, "docs")
DATA_DIR = os.path.join(DOCS_DIR, "data")
BASE_URL = "https://maneja.ramonrios.net"
REPO_URL = "https://github.com/RamonRiosJr/manual-del-conductor-espanol"
BMC_URL = "https://buymeacoffee.com/ramonriosjr"
GA4_ID = "G-CQ7K8LD3PY"

ALBERS_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-albers-10m.json"
GEO_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json"

with open(os.path.join(DATA_DIR, "jurisdictions.json"), encoding="utf-8") as _f:
    JURISDICTIONS = json.load(_f)

BY_FIPS = {j["fips"]: j for j in JURISDICTIONS}
AUDITED_SLUGS = {j["slug"] for j in JURISDICTIONS if j["audit_status"] == "audited"}
AUDITED_FIPS = {j["fips"] for j in JURISDICTIONS if j["audit_status"] == "audited"}

LABEL_OVERRIDES = {
    "VT": (871, 132),
    "NH": (896, 144),
    "NY": (836, 174),
    "PA": (808, 226),
    "WV": (768, 282),
    "VA": (804, 304),
    "NC": (804, 348),
    "MA": (942, 164),
    "RI": (942, 184),
    "CT": (942, 204),
    "NJ": (912, 232),
    "DE": (912, 254),
    "MD": (912, 276),
    "DC": (912, 298),
    "HI": (315, 558),
    "AK": (118, 502),
    "MI": (652, 212),
    "FL": (766, 496),
    "LA": (562, 456),
    "CA": (78, 290),
    "ID": (196, 178),
}

CALLOUT_ANCHORS = {
    "MA": (900, 170),
    "RI": (905, 185),
    "CT": (887, 193),
    "NJ": (862, 232),
    "DE": (855, 257),
    "MD": (832, 263),
    "DC": (828, 268),
}


def ga4_head_html():
    snippet = """  <!-- Google Analytics 4 (Anonymized + Outbound Event Tracking) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=__GA4_ID__"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', '__GA4_ID__', { anonymize_ip: true });
    document.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (!a) return;
      var href = a.href || '';
      if (href.indexOf('buymeacoffee.com') !== -1) {
        gtag('event', 'buymeacoffee_click', { link_url: href, page_path: location.pathname });
      } else if (href.indexOf('.gov') !== -1) {
        gtag('event', 'official_gov_click', { link_url: href, page_path: location.pathname });
      }
    });
  </script>"""
    return snippet.replace("__GA4_ID__", GA4_ID)


def footer_html(prefix="./"):
    return f"""  <footer>
    <div class="container">
      <div class="footer-grid">
        <div>
          <strong style="color: #f8fafc;">Ramon Rios Jr.</strong> · <a href="https://ramonrios.net" target="_blank" rel="noopener">RamonRios.net</a> · <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>
        </div>
        <div>
          <a href="{BMC_URL}" target="_blank" rel="noopener" style="color:#fde68a;font-weight:700;">☕ Invítame un Café</a> ·
          <a href="{prefix}">Mapa EE. UU. y PR (56)</a> ·
          <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub Repo</a> ·
          <a href="https://ramonrios.net/blog" target="_blank" rel="noopener">Blog</a> ·
          <a href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Contacto</a>
        </div>
      </div>
      <div class="legal-bar">
        <span><strong>Legal &amp; Compliance:</strong></span>
        <a href="{prefix}terms/">Terms of Service</a> ·
        <a href="{prefix}privacy/">Privacy &amp; SMS Policy</a> ·
        <a href="{prefix}service-policies/">Editorial, Audit &amp; Disclaimer Policies</a> ·
        <a href="{prefix}accessibility/">Accessibility Statement</a>
        <span style="margin-left:auto;">Powered by <strong>Coqui Cloud Dev Co.</strong> • Developed by <a href="https://ramonrios.net" target="_blank" rel="noopener">RamonRios.net</a></span>
      </div>
    </div>
  </footer>"""


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "manual-del-conductor-site-gen/2.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def decode_arcs(topo):
    arcs = topo["arcs"]
    tf = topo.get("transform")
    decoded = []
    for arc in arcs:
        pts = []
        x, y = 0, 0
        for dx, dy in arc:
            x += dx
            y += dy
            if tf:
                px = x * tf["scale"][0] + tf["translate"][0]
                py = y * tf["scale"][1] + tf["translate"][1]
            else:
                px, py = x, y
            pts.append((px, py))
        decoded.append(pts)
    return decoded


def ring_coords(ring_indices, decoded_arcs):
    coords = []
    for idx in ring_indices:
        arc = decoded_arcs[~idx][::-1] if idx < 0 else decoded_arcs[idx]
        if coords:
            coords.extend(arc[1:])
        else:
            coords.extend(arc)
    return coords


def simplify_ring(pts, min_dist):
    if len(pts) <= 4:
        return pts
    out = [pts[0]]
    lx, ly = pts[0]
    for px, py in pts[1:-1]:
        if math.hypot(px - lx, py - ly) >= min_dist:
            out.append((px, py))
            lx, ly = px, py
    out.append(pts[-1])
    return out if len(out) >= 3 else pts


def geom_to_rings(geom, decoded_arcs):
    rings = []
    gtype = geom["type"]
    if gtype == "Polygon":
        for r in geom["arcs"]:
            rings.append(ring_coords(r, decoded_arcs))
    elif gtype == "MultiPolygon":
        for poly in geom["arcs"]:
            for r in poly:
                rings.append(ring_coords(r, decoded_arcs))
    return rings


def polygon_area_and_centroid(pts):
    if len(pts) < 3:
        return 0.0, (0.0, 0.0)
    a = 0.0
    cx = 0.0
    cy = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        cross = x0 * y1 - x1 * y0
        a += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    area = abs(a) * 0.5
    if abs(a) < 1e-9:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return 0.0, ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    return area, (cx / (3.0 * a), cy / (3.0 * a))


def rings_to_svg_path(rings, min_dist=1.1, project_fn=None):
    parts = []
    for r in rings:
        sr = simplify_ring(r, min_dist)
        if len(sr) < 3:
            continue
        if project_fn:
            sr = [project_fn(x, y) for x, y in sr]
        coords = [f"{sr[0][0]:.1f},{sr[0][1]:.1f}"]
        for px, py in sr[1:]:
            coords.append(f"{px:.1f},{py:.1f}")
        parts.append("M" + "L".join(coords) + "Z")
    return "".join(parts)


def build_territory_mini_svg(rings, usps, is_live=False):
    raw_lons = [p[0] for r in rings for p in r]
    raw_lats = [p[1] for r in rings for p in r]
    if not raw_lons:
        return ""
    wrap_antimeridian = (max(raw_lons) - min(raw_lons)) > 180.0
    mid_lat = (min(raw_lats) + max(raw_lats)) / 2.0
    cos_lat = max(math.cos(math.radians(mid_lat)), 0.2)

    norm_rings = []
    for r in rings:
        nr = []
        for lon, lat in r:
            if wrap_antimeridian and lon < 0:
                lon += 360.0
            nr.append((lon * cos_lat, -lat))
        norm_rings.append(nr)

    all_pts = [p for r in norm_rings for p in r]
    minx = min(p[0] for p in all_pts)
    maxx = max(p[0] for p in all_pts)
    miny = min(p[1] for p in all_pts)
    maxy = max(p[1] for p in all_pts)
    span_x = max(maxx - minx, 0.02)
    span_y = max(maxy - miny, 0.02)
    W, H, PAD = 140.0, 68.0, 8.0
    scale = min((W - 2 * PAD) / span_x, (H - 2 * PAD) / span_y)
    ox = (W - span_x * scale) / 2.0
    oy = (H - span_y * scale) / 2.0

    def proj(x, y):
        return (ox + (x - minx) * scale, oy + (y - miny) * scale)

    d = rings_to_svg_path(norm_rings, min_dist=0.002, project_fn=proj)
    fill = "#10b981" if is_live else "#1d4ed8"
    stroke = "#fde68a" if is_live else "#93c5fd"
    return (
        f'<svg viewBox="0 0 140 68" class="territory-svg" aria-hidden="true">'
        f'<path d="{d}" fill="{fill}" fill-opacity="0.82" stroke="{stroke}" stroke-width="1.3" />'
        f"</svg>"
    )


def build_national_map_html():
    albers = fetch_json(ALBERS_URL)
    geo = fetch_json(GEO_URL)

    a_arcs = decode_arcs(albers)
    g_arcs = decode_arcs(geo)

    state_paths_svg = []
    state_labels_svg = []

    ordered_geoms = sorted(
        albers["objects"]["states"]["geometries"],
        key=lambda g: (1 if g.get("id") in AUDITED_FIPS else 0, g.get("id", ""))
    )

    for geom in ordered_geoms:
        fips = geom.get("id")
        if fips not in BY_FIPS:
            continue
        j = BY_FIPS[fips]
        usps, slug, name_es, agency = j["code"], j["slug"], j["name_es"], j["agency"]
        rings = geom_to_rings(geom, a_arcs)
        d = rings_to_svg_path(rings, min_dist=1.1)
        if not d:
            continue

        is_audited = j["audit_status"] == "audited"
        cls = "map-state live" if is_audited else "map-state"
        status_label = (
            f"Auditado 1-a-1 ({j['edition']}) · Flashcards + Simulador"
            if is_audited
            else "Activo: 32 Flashcards + 36 Preguntas MUTCD (Auditoría estatal en cola)"
        )

        state_paths_svg.append(
            f'<a href="./{slug}/" class="{cls}" '
            f'data-code="{usps}" data-name="{html.escape(name_es)}" '
            f'data-agency="{html.escape(agency)}" data-status="{html.escape(status_label)}" '
            f'aria-label="{html.escape(name_es)} ({usps}) — {html.escape(status_label)}">'
            f'<path d="{d}" />'
            f"<title>{html.escape(name_es)} ({usps}) — {html.escape(status_label)}</title>"
            f"</a>"
        )

        if usps in LABEL_OVERRIDES:
            lx, ly = LABEL_OVERRIDES[usps]
        else:
            best_area = -1.0
            lx, ly = 0.0, 0.0
            for r in rings:
                area, (cx, cy) = polygon_area_and_centroid(r)
                if area > best_area:
                    best_area = area
                    lx, ly = cx, cy
        lcls = "map-label live-label" if is_audited else "map-label"
        if usps in CALLOUT_ANCHORS:
            ax, ay = CALLOUT_ANCHORS[usps]
            state_labels_svg.append(
                f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{lx - 13:.1f}" y2="{ly:.1f}" '
                f'stroke="#60a5fa" stroke-opacity="0.55" stroke-width="0.9" pointer-events="none" />'
            )
            state_labels_svg.append(
                f'<a href="./{slug}/" class="map-state" data-code="{usps}" data-name="{html.escape(name_es)}" '
                f'data-agency="{html.escape(agency)}" data-status="{html.escape(status_label)}">'
                f'<text x="{lx:.1f}" y="{ly:.1f}" class="{lcls}" style="pointer-events:auto;cursor:pointer;">{usps}</text>'
                f'</a>'
            )
        else:
            state_labels_svg.append(f'<text x="{lx:.1f}" y="{ly:.1f}" class="{lcls}">{usps}</text>')

    geo_by_fips = {g.get("id"): g for g in geo["objects"]["states"]["geometries"]}
    territory_cards = []
    for fips in ("72", "78", "66", "69", "60", "11"):
        j = BY_FIPS[fips]
        usps, slug, name_es, cat, agency = j["code"], j["slug"], j["name_es"], j["category"], j["agency"]
        geom = geo_by_fips.get(fips)
        mini_svg = build_territory_mini_svg(geom_to_rings(geom, g_arcs), usps, is_live=False) if geom else ""
        badge_txt = "Territorio EE. UU." if cat == "territory" else "Distrito Federal"
        territory_cards.append(
            f'<a href="./{slug}/" class="terr-card" data-name="{html.escape(name_es)}" data-code="{usps}" data-agency="{html.escape(agency)}" data-status="Activo: 32 Flashcards + 36 Preguntas MUTCD">'
            f'  <div class="terr-top"><span class="terr-code">{usps}</span><span class="terr-kind">{badge_txt}</span></div>'
            f'  {mini_svg}'
            f'  <div class="terr-name">{html.escape(name_es)}</div>'
            f'  <div class="terr-agency">{html.escape(agency)}</div>'
            f'</a>'
        )

    sorted_jurs = sorted(
        JURISDICTIONS,
        key=lambda j: (
            0 if j["audit_status"] == "audited" else (1 if j["slug"] == "puerto-rico" else (2 if j["category"] in ("territory", "district") else 3)),
            j["name_es"]
        )
    )
    dir_cards = []
    for j in sorted_jurs:
        usps, slug, name_es, name_en, cat, agency = j["code"], j["slug"], j["name_es"], j["name_en"], j["category"], j["agency"]
        is_audited = j["audit_status"] == "audited"
        cat_key = "live" if is_audited else ("terr" if cat in ("territory", "district") else "pending")
        badge = f"✅ Auditado 1-a-1 · Simulador + Flashcards ({j['code']})" if is_audited else ("🏝️ Territorio / D.C. · Simulador MUTCD (36)" if cat in ("territory", "district") else "⏳ Simulador MUTCD (36) + Flashcards (32)")
        card_cls = "dir-card is-live" if is_audited else "dir-card"
        tags = f"{name_es} {name_en} {usps} {slug} {agency} {cat} {'auditado' if is_audited else 'pendiente'}".lower()
        dir_cards.append(
            f'<a href="./{slug}/" class="{card_cls}" data-cat="{cat_key}" data-live="{"1" if is_audited else "0"}" data-tags="{html.escape(tags)}">'
            f'  <div class="dir-head"><strong>{html.escape(name_es)}</strong><span class="dir-code">{usps}</span></div>'
            f'  <div class="dir-agency">{html.escape(agency)}</div>'
            f'  <div class="dir-badge">{badge}</div>'
            f'</a>'
        )

    audited_count = len(AUDITED_SLUGS)
    pending_count = len(JURISDICTIONS) - audited_count

    page_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Manual del Conductor en Español — Plataforma Interactiva (56 Jurisdicciones de EE. UU.)</title>
  <meta name="description" content="Plataforma gratuita y sin anuncios: 32 flashcards de señales MUTCD, 100 preguntas de práctica, glosario bilingüe EN↔ES y enlaces .gov para 56 jurisdicciones (UT, OH, CO auditadas)." />
  <meta name="keywords" content="Manual del Conductor en Español, Simulador DMV Estados Unidos Español, Flashcards Señales de Tránsito MUTCD, Manual Colorado DR 2337SP, Manual Ohio BMV, Manual Utah DLD, Puerto Rico CESCO, Ramon Rios Jr, Coqui Cloud Dev Co" />
  <meta name="author" content="Ramon Rios Jr. (RamonRios.net) · Coqui Cloud Dev Co." />
  <meta name="theme-color" content="#071426" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{BASE_URL}/" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Manual del Conductor en Español · RamonRios.net" />
  <meta property="og:title" content="Plataforma del Manual del Conductor en Español — 56 Jurisdicciones de EE. UU." />
  <meta property="og:description" content="56 jurisdicciones activas con flashcards 3D de señales MUTCD, simulador de examen, glosario bilingüe EN↔ES y auditoría 1-a-1 (UT, OH, CO)." />
  <meta property="og:url" content="{BASE_URL}/" />
  <meta property="og:image" content="{BASE_URL}/social-preview.png" />
  <meta property="og:image:alt" content="Mapa interactivo de los 50 estados de EE. UU., Puerto Rico y territorios — Manual del Conductor en Español" />
  <meta property="og:image:width" content="1280" />
  <meta property="og:image:height" content="640" />
  <meta property="og:locale" content="es_US" />
  <meta property="og:locale:alternate" content="en_US" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Plataforma del Manual del Conductor en Español (EE. UU. y PR)" />
  <meta name="twitter:description" content="Flashcards 3D, simulador de examen y glosario bilingüe gratis para las 56 jurisdicciones de EE. UU. y territorios." />
  <meta name="twitter:image" content="{BASE_URL}/social-preview.png" />

  <script type="application/ld+json">
  {json.dumps({
      "@context": "https://schema.org",
      "@graph": [
          {
              "@type": "WebSite",
              "name": "Manual del Conductor en Español (Plataforma Nacional de Estudio)",
              "url": f"{BASE_URL}/",
              "inLanguage": ["es", "en"],
              "dateModified": "2026-12-10",
              "author": {
                  "@type": "Person",
                  "name": "Ramon Rios Jr.",
                  "url": "https://ramonrios.net",
                  "email": "info@ramonrios.net",
                  "sameAs": [
                      "https://ramonrios.net",
                      "https://ramonrios.net/blog",
                      "https://github.com/RamonRiosJr",
                      "https://www.linkedin.com/in/ramon-rios-a8ba3035/"
                  ]
              },
              "publisher": {
                  "@type": "Organization",
                  "name": "Coqui Cloud Dev Co.",
                  "url": "https://ramonrios.net"
              }
          },
          {
              "@type": "CollectionPage",
              "name": "Mapa Interactivo y Simulador de Manejo en Español (56 Jurisdicciones)",
              "url": f"{BASE_URL}/",
              "dateModified": "2026-12-10",
              "description": "Directorio interactivo con 32 flashcards MUTCD, 100 preguntas de simulador, glosario bilingüe y enlaces oficiales .gov para los 50 estados, D.C., Puerto Rico y territorios."
          },
          {
              "@type": "Dataset",
              "name": "Base Estructurada y Chunks RAG de Reglas Viales y Señales MUTCD en Español (56 Jurisdicciones)",
              "description": "Dataset JSON abierto y gratuito con metadatos de las 56 jurisdicciones de EE. UU., 32 señales FHWA MUTCD, 44 términos bilingües y 73 chunks RAG compactos.",
              "url": f"{BASE_URL}/data/manifest.json",
              "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
              "isAccessibleForFree": True,
              "dateModified": "2026-12-10",
              "distribution": [
                  {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/jurisdictions.json"},
                  {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE_URL}/data/rag_chunks.json"}
              ]
          },
          {
              "@type": "FAQPage",
              "mainEntity": [
                  {
                      "@type": "Question",
                      "name": "¿Es esta una plataforma oficial de algún DMV, DLD o BMV?",
                      "acceptedAnswer": {"@type": "Answer", "text": "No. Es un recurso educativo comunitario gratuito e independiente operado por Coqui Cloud Dev Co. y Ramon Rios Jr. (RamonRios.net). En caso de discrepancia siempre prevalecen el manual oficial .gov y los estatutos locales."}
                  },
                  {
                      "@type": "Question",
                      "name": "¿Qué estados ya están auditados 1-a-1 y cómo funcionan los demás?",
                      "acceptedAnswer": {"@type": "Answer", "text": "Utah (UT), Ohio (OH) y Colorado (CO) están auditados 1-a-1 con bancos estatales propios. Las otras 53 jurisdicciones ya están activas con 32 flashcards MUTCD, 36 preguntas federales MUTCD/AAMVA y enlace directo a su portal oficial .gov."}
                  },
                  {
                      "@type": "Question",
                      "name": "¿La plataforma tiene algún costo o requiere registro?",
                      "acceptedAnswer": {"@type": "Answer", "text": "Es 100% gratuita, sin anuncios y sin registro. El progreso de flashcards y puntajes se guarda localmente en tu navegador."}
                  }
              ]
          }
      ]
  }, ensure_ascii=False)}
  </script>

{ga4_head_html()}

  <style>
    :root {{
      --bg: #071426;
      --bg-elev: #0c213d;
      --bg-card: #102a4c;
      --border: rgba(147, 197, 253, 0.22);
      --text: #f1f5f9;
      --muted: #cbd5e1;
      --subtle: #94a3b8;
      --blue: #2563eb;
      --gold: #e2b857;
      --green: #10b981;
      --maxw: 1180px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: radial-gradient(circle at top right, #123462 0%, var(--bg) 50%);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.6;
    }}
    a {{ color: #93c5fd; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .container {{ width: 100%; max-width: var(--maxw); margin: 0 auto; padding: 0 20px; }}
    .notice-bar {{
      background: rgba(11, 30, 56, 0.96);
      border-bottom: 1px solid var(--border);
      padding: 10px 16px;
      text-align: center;
      font-size: 0.85rem;
      color: #fde68a;
      font-weight: 600;
    }}
    .top-nav {{
      background: rgba(7, 20, 38, 0.9);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 50;
    }}
    .nav-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      padding: 12px 0;
      flex-wrap: wrap;
    }}
    .brand {{ font-weight: 800; color: #ffffff; font-size: 0.98rem; }}
    .brand span {{ color: var(--gold); }}
    .nav-links {{ display: flex; gap: 15px; flex-wrap: wrap; font-size: 0.88rem; font-weight: 600; }}
    .nav-links a {{ color: var(--muted); }}
    .nav-links a:hover {{ color: #ffffff; }}

    .hero {{ padding: 34px 0 26px; border-bottom: 1px solid var(--border); }}
    .pill {{
      display: inline-block;
      padding: 5px 14px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.16);
      border: 1px solid rgba(147, 197, 253, 0.4);
      color: #fde68a;
      font-size: 0.77rem;
      font-weight: 700;
      letter-spacing: 0.7px;
      text-transform: uppercase;
      margin-bottom: 12px;
    }}
    h1 {{
      margin: 0 0 10px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(1.9rem, 3.6vw, 2.75rem);
      line-height: 1.13;
      color: #ffffff;
    }}
    .hero-sub {{ margin: 0 0 18px; font-size: 1.02rem; color: var(--muted); max-width: 900px; }}
    .cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 10px 16px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.91rem;
      cursor: pointer;
      border: 1px solid transparent;
      text-decoration: none !important;
      transition: transform 0.14s ease, filter 0.14s ease;
    }}
    .btn:hover {{ transform: translateY(-1px); filter: brightness(1.06); }}
    .btn-live {{
      background: linear-gradient(135deg, #059669, #047857);
      color: #ffffff;
      border-color: #34d399;
      box-shadow: 0 8px 22px rgba(16, 185, 129, 0.25);
    }}
    .btn-primary {{ background: linear-gradient(135deg, #2563eb, #1d4ed8); color: #ffffff; border-color: #60a5fa; }}
    .btn-secondary {{ background: var(--bg-card); color: #e2e8f0; border-color: var(--border); }}

    .audit-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 11px;
      margin-bottom: 20px;
    }}
    .audit-stat {{
      background: rgba(16, 42, 76, 0.78);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 12px 15px;
    }}
    .audit-stat strong {{ display: block; font-size: 1.25rem; color: #ffffff; }}
    .audit-stat span {{ font-size: 0.82rem; color: var(--subtle); }}

    .map-shell {{
      background: rgba(11, 29, 54, 0.94);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px 20px 22px;
      box-shadow: 0 22px 48px rgba(0, 0, 0, 0.45);
    }}
    .map-topbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 12px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }}
    .legend {{ display: flex; flex-wrap: wrap; gap: 14px; font-size: 0.85rem; color: var(--muted); }}
    .legend-item {{ display: inline-flex; align-items: center; gap: 7px; font-weight: 600; }}
    .swatch {{ width: 13px; height: 13px; border-radius: 4px; display: inline-block; }}
    .swatch.live {{ background: #10b981; border: 1px solid #fde68a; }}
    .swatch.up {{ background: #163a6b; border: 1px solid #60a5fa; }}
    .map-readout {{
      background: rgba(7, 20, 38, 0.78);
      border: 1px solid rgba(147, 197, 253, 0.3);
      border-radius: 10px;
      padding: 8px 14px;
      font-size: 0.87rem;
      color: #fde68a;
      font-weight: 600;
      min-width: 280px;
    }}
    .us-svg {{ width: 100%; height: auto; display: block; max-height: 540px; user-select: none; }}
    .map-state path {{ fill: #163a6b; stroke: #0b1b33; stroke-width: 1.1; transition: fill 0.15s ease, stroke 0.15s ease; cursor: pointer; }}
    .map-state:hover path, .map-state:focus path {{ fill: #2563eb; stroke: #93c5fd; stroke-width: 1.6; }}
    .map-state.live path {{ fill: #059669; stroke: #fde68a; stroke-width: 2.1; }}
    .map-state.live:hover path, .map-state.live:focus path {{ fill: #10b981; stroke: #ffffff; stroke-width: 2.4; }}
    .map-label {{ fill: #cbd5e1; font-size: 10.5px; font-weight: 700; text-anchor: middle; dominant-baseline: central; pointer-events: none; }}
    .map-label.live-label {{ fill: #ffffff; font-size: 12px; font-weight: 900; }}

    .terr-heading {{ margin: 18px 0 10px; display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px; }}
    .terr-heading strong {{ color: #ffffff; font-size: 1rem; }}
    .terr-heading span {{ color: var(--subtle); font-size: 0.84rem; }}
    .terr-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(168px, 1fr)); gap: 11px; }}
    .terr-card {{
      background: var(--bg-card);
      border: 1px solid rgba(147, 197, 253, 0.3);
      border-radius: 11px;
      padding: 11px 12px;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      transition: transform 0.14s ease, border-color 0.14s ease;
      text-decoration: none !important;
    }}
    .terr-card:hover {{ transform: translateY(-2px); border-color: #60a5fa; background: #163a6b; }}
    .terr-top {{ width: 100%; display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }}
    .terr-code {{ font-weight: 900; color: #fde68a; font-size: 0.85rem; }}
    .terr-kind {{ font-size: 0.7rem; color: #93c5fd; font-weight: 700; }}
    .territory-svg {{ width: 100%; max-width: 132px; height: 58px; margin: 2px 0 4px; }}
    .terr-name {{ font-weight: 800; color: #ffffff; font-size: 0.9rem; line-height: 1.25; }}
    .terr-agency {{ font-size: 0.74rem; color: var(--subtle); margin-top: 3px; line-height: 1.3; }}

    section {{ padding: 40px 0; border-bottom: 1px solid var(--border); }}
    h2 {{ margin: 0 0 10px; font-family: Georgia, "Times New Roman", serif; font-size: 1.65rem; color: #ffffff; }}
    .section-lead {{ margin: 0 0 20px; color: var(--muted); max-width: 840px; }}

    .filter-bar {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 16px; }}
    .search-input {{
      flex: 1;
      min-width: 240px;
      padding: 11px 14px;
      border-radius: 10px;
      border: 1px solid rgba(147, 197, 253, 0.35);
      background: var(--bg-elev);
      color: #ffffff;
      font-size: 0.95rem;
    }}
    .search-input::placeholder {{ color: var(--subtle); }}
    .f-btn {{ padding: 9px 13px; border-radius: 9px; border: 1px solid var(--border); background: var(--bg-elev); color: var(--muted); font-weight: 700; font-size: 0.85rem; cursor: pointer; }}
    .f-btn.active {{ background: #2563eb; border-color: #60a5fa; color: #ffffff; }}
    .dir-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 11px; }}
    .dir-card {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 13px 15px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      text-decoration: none !important;
      transition: transform 0.13s ease, border-color 0.13s ease;
    }}
    .dir-card:hover {{ transform: translateY(-2px); border-color: #60a5fa; }}
    .dir-card.hidden {{ display: none; }}
    .dir-card.is-live {{ background: rgba(6, 78, 59, 0.38); border-color: rgba(52, 211, 153, 0.65); }}
    .dir-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
    .dir-head strong {{ color: #ffffff; font-size: 0.98rem; }}
    .dir-code {{ font-weight: 800; color: var(--gold); font-size: 0.84rem; }}
    .dir-agency {{ font-size: 0.8rem; color: var(--subtle); margin: 5px 0 8px; line-height: 1.35; }}
    .dir-badge {{ font-size: 0.78rem; font-weight: 700; color: #93c5fd; }}
    .dir-card.is-live .dir-badge {{ color: #6ee7b7; }}

    .card-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(255px, 1fr)); gap: 15px; }}
    .card {{ background: var(--bg-elev); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; display: flex; flex-direction: column; justify-content: space-between; }}
    .card h3 {{ margin: 0 0 8px; font-size: 1.02rem; color: #93c5fd; }}
    .card p {{ margin: 0 0 12px; font-size: 0.91rem; color: var(--muted); }}
    .card p:last-child {{ margin-bottom: 0; }}

    .leader-box {{
      background: linear-gradient(135deg, rgba(16, 42, 76, 0.95), rgba(12, 33, 61, 0.95));
      border: 1px solid rgba(147, 197, 253, 0.35);
      border-left: 5px solid #3b82f6;
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 22px;
    }}
    .disclaimer-box {{
      background: rgba(16, 42, 76, 0.72);
      border: 1px solid rgba(226, 184, 87, 0.42);
      border-left: 5px solid var(--gold);
      border-radius: 12px;
      padding: 20px 22px;
    }}
    .disclaimer-box h3 {{ margin: 0 0 8px; color: #fde68a; font-size: 1.05rem; }}
    .disclaimer-box p {{ margin: 0 0 10px; font-size: 0.91rem; color: var(--muted); }}
    .disclaimer-box p:last-child {{ margin-bottom: 0; }}
    footer {{ padding: 34px 0 46px; color: var(--subtle); font-size: 0.88rem; }}
    .footer-grid {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 18px; align-items: center; }}
    .legal-bar {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--border); font-size: 0.84rem; }}
  </style>
</head>
<body>
  <div class="notice-bar">
    PLATAFORMA EDUCATIVA COMUNITARIA NO OFICIAL · GRATUITA · SIN ANUNCIOS — 56 Jurisdicciones con Flashcards 3D, Simulador de Examen y Glosario Bilingüe EN↔ES
  </div>

  <nav class="top-nav">
    <div class="container nav-inner">
      <a class="brand" href="./">Manual del Conductor <span>en Español</span></a>
      <div class="nav-controls">
        <div class="nav-links">
          <a href="#mapa">Mapa (56)</a>
          <a href="#directorio">Directorio</a>
          <a href="./utah/">Utah</a>
          <a href="./ohio/">Ohio</a>
          <a href="./colorado/">Colorado</a>
          <a href="./puerto-rico/">Puerto Rico</a>
          <a href="#comunidad">Comunidad</a>
          <a href="{BMC_URL}" target="_blank" rel="noopener" style="color:#fde68a;font-weight:700;">☕ Apoyar</a>
        </div>
      </div>
    </div>
  </nav>

  <header class="hero">
    <div class="container">
      <span class="pill">50 Estados + Washington D.C. + Puerto Rico + 4 Territorios de EE. UU.</span>
      <h1>Plataforma de Estudio del Manual del Conductor en Español</h1>
      <p class="hero-sub">
        Todas las <strong>56 jurisdicciones</strong> ya son funcionales desde hoy con <strong>32 flashcards interactivas de señales MUTCD (EN↔ES)</strong>, <strong>simulador de examen con cronómetro</strong>, glosario bilingüe y enlaces directos a los portales oficiales <code>.gov</code>. Auditamos estado por estado 1-a-1 con transparencia total.
      </p>

      <div class="cta-row">
        <a class="btn btn-live" href="./utah/">✅ Utah (Auditado · 20 + 36 Preg.)</a>
        <a class="btn btn-live" href="./ohio/">✅ Ohio (Auditado · 20 + 36 Preg.)</a>
        <a class="btn btn-live" href="./colorado/">✅ Colorado (Auditado · 24 + 36 Preg.)</a>
        <a class="btn btn-primary" href="./puerto-rico/">Puerto Rico (DTOP / CESCO)</a>
      </div>

      <div class="audit-strip">
        <div class="audit-stat"><strong>56 / 56 Activas</strong><span>Flashcards + Simulador + Glosario EN↔ES</span></div>
        <div class="audit-stat"><strong>{audited_count} / 56 Auditadas 1-a-1</strong><span>Utah (UT), Ohio (OH) y Colorado (CO)</span></div>
        <div class="audit-stat"><strong>{pending_count} en Cola de Auditoría</strong><span>Activas con base federal MUTCD/AAMVA</span></div>
        <div class="audit-stat"><strong>73 Chunks RAG</strong><span>Base estructurada lista para IA de bajo costo</span></div>
      </div>

      <div id="mapa" class="map-shell">
        <div class="map-topbar">
          <div class="legend">
            <span class="legend-item"><span class="swatch live"></span> Auditado 1-a-1 (UT, OH, CO — Banco estatal + MUTCD)</span>
            <span class="legend-item"><span class="swatch up"></span> Activo: Flashcards + 36 Preguntas MUTCD (Auditoría estatal pendiente)</span>
          </div>
          <div id="mapReadout" class="map-readout">
            Pasa o toca cualquier estado: clic abre su simulador
          </div>
        </div>

        <svg class="us-svg" viewBox="0 0 975 610" role="img" aria-label="Mapa interactivo de los 50 estados de EE. UU. y Washington D.C.">
          <g>
            {"".join(state_paths_svg)}
          </g>
          <g>
            {"".join(state_labels_svg)}
          </g>
        </svg>

        <div id="territorios" class="terr-heading">
          <strong>Puerto Rico, Washington D.C. y Territorios de EE. UU. (Estándares MUTCD / REAL ID)</strong>
          <span>Haz clic en cualquiera para abrir sus flashcards, simulador y enlace oficial</span>
        </div>
        <div class="terr-grid">
          {"".join(territory_cards)}
        </div>
      </div>
    </div>
  </header>

  <main>
    <section id="directorio">
      <div class="container">
        <h2>Directorio Completo de las 56 Jurisdicciones</h2>
        <p class="section-lead">
          Busca por nombre, siglas (<code>CO</code>, <code>OH</code>, <code>UT</code>, <code>PR</code>, <code>TX</code>, <code>FL</code>) o agencia oficial. Cada tarjeta abre su simulador interactivo y estado de auditoría.
        </p>
        <div class="filter-bar">
          <input type="search" id="dirSearch" class="search-input" placeholder="Buscar estado o territorio (ej. Colorado, Ohio, Utah, Texas, Florida, Puerto Rico)..." aria-label="Buscar estado o territorio" />
          <button type="button" class="f-btn active" data-filter="all">Todas (56)</button>
          <button type="button" class="f-btn" data-filter="live">Auditadas 1-a-1 ({audited_count})</button>
          <button type="button" class="f-btn" data-filter="pending">Pendientes Auditoría ({pending_count})</button>
          <button type="button" class="f-btn" data-filter="terr">Puerto Rico, D.C. y Territorios (6)</button>
        </div>
        <div id="dirGrid" class="dir-grid">
          {"".join(dir_cards)}
        </div>
      </div>
    </section>

    <section id="arquitectura">
      <div class="container">
        <h2>¿Por Qué Esta Plataforma Es Diferente a Un PDF Traducido?</h2>
        <p class="section-lead">
          Muchos estados ya ofrecen un PDF en español, pero estudiar de un documento largo no prepara para los letreros en inglés de la calle ni para las preguntas trampa. Nuestra plataforma resuelve cuatro problemas clave:
        </p>
        <div class="card-grid">
          <article class="card">
            <h3>1. Flashcards 3D EN ↔ ES (MUTCD)</h3>
            <p>32 señales vectoriales nítidas con el letrero real en inglés adelante (<code>YIELD</code>, <code>NO PASSING ZONE</code>, <code>WRONG WAY</code>) y explicación + tip de examen en español atrás.</p>
          </article>
          <article class="card">
            <h3>2. Simulador Real + Repaso de Falladas</h3>
            <p>Elige Modo Práctica (explicación inmediata con cita legal) o Modo Examen con cronómetro, y vuelve a presentar solo las preguntas que fallaste.</p>
          </article>
          <article class="card">
            <h3>3. Auditoría Transparente Estado × Estado</h3>
            <p>Cada página muestra su fecha de verificación y enlaza directo al portal oficial <code>.gov</code> para nunca confundir reglas locales con estándares generales.</p>
          </article>
          <article class="card">
            <h3>4. Base JSON/RAG Lista para Tutor IA</h3>
            <p>Toda la plataforma consume datos estructurados en <code>docs/data/</code> (<code>73</code> bloques compactos RAG) para responder dudas con precisión casi sin consumo de tokens.</p>
          </article>
        </div>
      </div>
    </section>

    <section id="comunidad">
      <div class="container">
        <div class="leader-box">
          <span class="pill" style="margin-bottom: 10px;">Liderazgo Comunitario y Tecnología · RamonRios.net</span>
          <h2 style="margin-bottom: 8px;">Conoce al Autor: Ramon Rios Jr.</h2>
          <p class="section-lead" style="margin-bottom: 18px;">
            Arquitecto de Sistemas Empresariales, Ingeniero Puertorriqueño y Líder Tecnológico Comunitario. Construyo herramientas gratuitas, sistemas de IA gobernados por humanos y recursos educativos abiertos para empoderar a nuestra comunidad latina en todo Estados Unidos y Puerto Rico.
          </p>
          <div style="background: rgba(226, 184, 87, 0.10); border: 1px solid rgba(226, 184, 87, 0.38); border-left: 4px solid #e2b857; border-radius: 10px; padding: 14px 16px; margin-bottom: 18px; color: #f1f5f9; font-size: 0.95rem;">
            <strong style="color: #fde68a;">Dedicación — Cómo Nació Este Proyecto:</strong>
            Dedicado a mi amigo <em>handyman</em> <strong>Samuel</strong>, quien me inspiró a crear esta idea. Aunque solo me pidió que le tradujera el libro de Utah, quise hacer esas <strong>115 páginas</strong> verdaderamente accesibles, claras y fáciles de entender — y de ahí nació esta plataforma gratuita para toda nuestra comunidad en Estados Unidos, Puerto Rico y los territorios.
          </div>
          <div class="cta-row" style="margin: 0;">
            <a class="btn" style="background: linear-gradient(135deg, #f59e0b, #d97706); color: #071426; border-color: #fde68a; font-weight: 800;" href="{BMC_URL}" target="_blank" rel="noopener">☕ Invítame un Café (Apoyo Voluntario)</a>
            <a class="btn btn-primary" href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirme a Nuevos Estados y Blogs</a>
            <a class="btn btn-secondary" href="https://ramonrios.net/blog" target="_blank" rel="noopener">Leer Blog en RamonRios.net</a>
            <a class="btn btn-secondary" href="https://ramonrios.net/showcase" target="_blank" rel="noopener">Ver Proyectos en Vivo</a>
            <a class="btn btn-secondary" href="{REPO_URL}/subscription" target="_blank" rel="noopener">Seguir Releases en GitHub</a>
          </div>
          <p style="margin: 12px 0 0; font-size: 0.83rem; color: #cbd5e1;">
            <strong>100% Gratis Siempre:</strong> El acceso a los simuladores, flashcards y guías nunca tendrá costo ni anuncios. Las contribuciones voluntarias en Buy Me a Coffee apoyan el hosting, herramientas abiertas y nuevas auditorías (jamás la venta de manuales oficiales).
          </p>
        </div>
      </div>
    </section>

    <section id="aviso-legal" style="border-bottom: none;">
      <div class="container">
        <div class="disclaimer-box">
          <h3>Aviso Legal y Descargo de Responsabilidad / Legal Disclaimer</h3>
          <p><strong>Español:</strong> Plataforma educativa comunitaria no oficial, independiente y gratuita sin fines de lucro. Sin afiliación con ningún gobierno estatal, territorial ni federal (DMV, DLD, BMV, DPS, DOT, DTOP/CESCO ni AAMVA). En caso de discrepancia siempre prevalecen el manual oficial vigente y la ley de cada jurisdicción. <strong>Prohibida su venta.</strong> Consultas o retiro inmediato: <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>.</p>
          <p><strong>English:</strong> Unofficial, independent, free non-commercial Spanish educational study platform. Not affiliated with any U.S. state, territorial, or federal agency or AAMVA. Official agency handbooks and statutes always govern. <strong>Not for sale.</strong> Inquiries: <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>.</p>
        </div>
      </div>
    </section>
  </main>

{footer_html("./")}

  <script>
    (function () {{
      const readout = document.getElementById("mapReadout");
      const defaultMsg = "Pasa o toca cualquier estado: clic abre su simulador";
      document.querySelectorAll(".map-state, .terr-card").forEach((el) => {{
        const update = () => {{
          const nm = el.dataset.name || "";
          const cd = el.dataset.code || "";
          const ag = el.dataset.agency || "";
          const st = el.dataset.status || "Clic para abrir simulador";
          readout.textContent = `${{nm}} (${{cd}}) · ${{ag}} — ${{st}}`;
        }};
        el.addEventListener("mouseenter", update);
        el.addEventListener("focus", update);
        el.addEventListener("mouseleave", () => {{ readout.textContent = defaultMsg; }});
      }});

      const dirSearch = document.getElementById("dirSearch");
      const filterBtns = Array.from(document.querySelectorAll(".f-btn"));
      const dirCards = Array.from(document.querySelectorAll("#dirGrid .dir-card"));
      let activeFilter = "all";

      function applyFilters() {{
        const q = dirSearch.value.trim().toLowerCase();
        dirCards.forEach((card) => {{
          const cat = card.dataset.cat;
          const isLive = card.dataset.live === "1";
          const tags = card.dataset.tags || "";
          const matchCat =
            activeFilter === "all" ||
            (activeFilter === "live" && isLive) ||
            (activeFilter === "pending" && !isLive) ||
            (activeFilter === "terr" && cat === "terr");
          const matchQ = !q || tags.includes(q);
          card.classList.toggle("hidden", !(matchCat && matchQ));
        }});
      }}

      dirSearch.addEventListener("input", applyFilters);
      filterBtns.forEach((btn) => {{
        btn.addEventListener("click", () => {{
          activeFilter = btn.dataset.filter;
          filterBtns.forEach((b) => b.classList.toggle("active", b === btn));
          applyFilters();
        }});
      }});
    }})();
  </script>
</body>
</html>
"""
    with open(os.path.join(DOCS_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_html)
    print(f"Wrote {os.path.join(DOCS_DIR, 'index.html')} ({len(state_paths_svg)} mainland states + {len(territory_cards)} territory/DC cards)")


def build_subpages():
    count = 0
    for j in JURISDICTIONS:
        usps, slug, name_es, name_en, agency, agency_url = (
            j["code"], j["slug"], j["name_es"], j["name_en"], j["agency"], j["agency_url"]
        )
        sub_dir = os.path.join(DOCS_DIR, slug)
        os.makedirs(sub_dir, exist_ok=True)

        is_audited = j["audit_status"] == "audited"
        robots = "index, follow" if (is_audited or slug == "puerto-rico") else "noindex, follow"
        canon = f"{BASE_URL}/{slug}/"
        state_q_counts = {"utah": 20, "ohio": 20, "colorado": 24}
        if is_audited:
            sc = state_q_counts.get(slug, 20)
            desc = (
                f"Simulador verificado de {name_es} ({usps}) con {sc} preguntas estatales + 36 MUTCD, 32 flashcards de señales, escalera numérica ({j['edition']}) y guía {agency}. Gratis y sin anuncios."
            )
            title_txt = f"Manual del Conductor y Simulador de {name_es} ({usps}) en Español — Auditado"
        else:
            desc = (
                f"Estudia para {name_es} ({usps} — {agency}) con 32 flashcards 3D de señales MUTCD (EN↔ES), simulador de 36 preguntas federales, glosario de 44 términos y enlace oficial .gov. Gratis."
            )
            title_txt = f"Manual del Conductor y Simulador de {name_es} ({usps}) en Español"
        kw = (
            f"Manual del Conductor {name_es} en Español, {name_en} Driver Handbook Spanish, examen de manejo {name_es}, "
            f"{agency}, {usps} DMV español, flashcards señales tránsito MUTCD, Ramon Rios Jr"
        )
        ld_graph = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "LearningResource",
                    "name": f"Simulador de Examen y Flashcards — {name_es} ({usps})",
                    "description": desc,
                    "educationalUse": "Practice Test & Flashcards",
                    "inLanguage": "es",
                    "isAccessibleForFree": True,
                    "dateModified": j.get("last_verified") or "2026-12-10",
                    "url": canon,
                    "author": {"@type": "Person", "name": "Ramon Rios Jr.", "url": "https://ramonrios.net"},
                    "publisher": {"@type": "Organization", "name": "Coqui Cloud Dev Co.", "url": "https://ramonrios.net"},
                },
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Inicio (56 Jurisdicciones)", "item": f"{BASE_URL}/"},
                        {"@type": "ListItem", "position": 2, "name": f"{name_es} ({usps})", "item": canon},
                    ],
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": f"¿Cuál es la agencia oficial de licencias de conducir en {name_es} ({usps})?",
                            "acceptedAnswer": {"@type": "Answer", "text": f"La agencia oficial es {agency} ({agency_url}). Esta plataforma es un recurso educativo comunitario no oficial; siempre prevalecen el manual oficial vigente y las leyes estatales."},
                        },
                        {
                            "@type": "Question",
                            "name": f"¿Cuál es el estado de auditoría actual de {name_es} en esta plataforma?",
                            "acceptedAnswer": {"@type": "Answer", "text": j["exam"]["note"]},
                        },
                    ],
                },
            ],
        }

        sub_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title_txt)} | RamonRios.net</title>
  <meta name="description" content="{html.escape(desc)}" />
  <meta name="keywords" content="{html.escape(kw)}" />
  <meta name="author" content="Ramon Rios Jr. (RamonRios.net) · Coqui Cloud Dev Co." />
  <meta name="theme-color" content="#071426" />
  <meta name="robots" content="{robots}" />
  <link rel="canonical" href="{canon}" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Manual del Conductor en Español · RamonRios.net" />
  <meta property="og:title" content="{html.escape(title_txt)}" />
  <meta property="og:description" content="{html.escape(desc)}" />
  <meta property="og:url" content="{canon}" />
  <meta property="og:image" content="{BASE_URL}/social-preview.png" />
  <meta property="og:image:alt" content="Manual del Conductor y Simulador de {html.escape(name_es)} ({usps}) en Español" />
  <meta property="og:locale" content="es_US" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(title_txt)}" />
  <meta name="twitter:description" content="{html.escape(desc)}" />
  <meta name="twitter:image" content="{BASE_URL}/social-preview.png" />

  <script type="application/ld+json">
  {json.dumps(ld_graph, ensure_ascii=False)}
  </script>
{ga4_head_html()}
  <link rel="stylesheet" href="../assets/platform.css" />
</head>
<body>
  <div class="notice-bar">
    PLATAFORMA EDUCATIVA COMUNITARIA NO OFICIAL · GRATUITA — Fuente oficial de {html.escape(name_es)}: <a href="{html.escape(agency_url)}" target="_blank" rel="noopener">{html.escape(agency_url)}</a>
  </div>

  <nav class="top-nav">
    <div class="container nav-inner">
      <a class="brand" href="../">← Mapa Nacional · <span>{html.escape(name_es)} ({usps})</span></a>
      <div class="nav-controls">
        <div class="nav-links">
          <a href="../">Inicio (56)</a>
          <a href="../utah/">UT</a>
          <a href="../ohio/">OH</a>
          <a href="../colorado/">CO</a>
          <a href="../puerto-rico/">PR</a>
          <a href="../#comunidad">Comunidad</a>
          <a href="{BMC_URL}" target="_blank" rel="noopener" style="color:#fde68a;font-weight:700;">☕ Apoyar</a>
        </div>
        <select id="jurSwitcher" class="jur-select" aria-label="Cambiar estado o territorio"></select>
      </div>
    </div>
  </nav>

  <main id="platformApp" data-slug="{html.escape(slug)}">
    <div class="container" style="padding:48px 20px;">
      <p style="color:#cbd5e1;">Cargando simulador, flashcards MUTCD y glosario de {html.escape(name_es)}...</p>
    </div>
  </main>

{footer_html("../")}
  <script src="../assets/platform.js"></script>
</body>
</html>
"""
        with open(os.path.join(sub_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(sub_html)
        count += 1
    print(f"Wrote {count} interactive jurisdiction platform subpages in {DOCS_DIR}")


def build_legal_pages():
    pages = [
        (
            "terms",
            "Términos de Servicio / Terms of Service",
            "Terms of Service governing the Manual del Conductor en Español educational study platform operated by Coqui Cloud Dev Co. and RamonRios.net.",
            """
            <h1>Términos de Servicio / Terms of Service</h1>
            <p class="lead">Última actualización / Last updated: 10 de diciembre de 2026 · Entidad operadora: <strong>Coqui Cloud Dev Co.</strong> (<code>RamonRios.net</code>).</p>
            <div class="card-grid">
              <article class="card">
                <h3>1. Naturaleza Educativa y Sin Afiliación Gubernamental</h3>
                <p>Esta plataforma es un recurso educativo independiente, gratuito y sin fines de lucro. <strong>Coqui Cloud Dev Co.</strong> y <strong>Ramon Rios Jr.</strong> no están afiliados, respaldados ni patrocinados por ningún DMV, DLD, BMV, DPS, DOT, DTOP/CESCO ni por la American Association of Motor Vehicle Administrators (AAMVA).</p>
              </article>
              <article class="card">
                <h3>2. Prevalencia de la Ley y Manuales Oficiales (.gov)</h3>
                <p>Las señales, simuladores, resúmenes numéricos y glosarios tienen únicamente fines de estudio. En caso de discrepancia, error o cambio legislativo reciente, <strong>siempre prevalecen los estatutos estatales/territoriales vigentes y el manual oficial publicado en el portal <code>.gov</code> de la agencia correspondiente</strong>. Este sitio no constituye asesoría legal.</p>
              </article>
              <article class="card">
                <h3>3. Uso Gratuito, Prohibición de Venta y Apoyo Voluntario</h3>
                <p>El acceso a los simuladores, flashcards y guías originales es 100% gratuito bajo licencia Creative Commons <strong>CC BY-NC-SA 4.0</strong>. Queda prohibida la venta, reventa comercial o suplantación gubernamental utilizando este material. Las propinas o aportes opcionales mediante <a href="https://buymeacoffee.com/ramonriosjr" target="_blank" rel="noopener">Buy Me a Coffee</a> son estrictamente voluntarios para sostener la infraestructura abierta y nunca condicionan ni restringen el acceso.</p>
              </article>
              <article class="card">
                <h3>4. Limitación de Responsabilidad y Ley Aplicable</h3>
                <p>El servicio se ofrece «tal cual» (<em>AS IS</em>) sin garantías de aprobación en exámenes ni inmunidad frente a infracciones de tránsito. En la máxima medida permitida por la ley, <strong>Coqui Cloud Dev Co.</strong> no será responsable por daños indirectos derivados del uso de esta guía. Estos términos se rigen por las leyes del Estado de Colorado, EE. UU.</p>
              </article>
            </div>
            """
        ),
        (
            "privacy",
            "Política de Privacidad y Comunicaciones SMS / Privacy & SMS Policy",
            "Privacy Policy, Colorado Privacy Act (CPA) / CCPA rights, local browser storage disclosure, and TCPA/A2P 10DLC SMS compliance for Coqui Cloud Dev Co.",
            """
            <h1>Política de Privacidad y Comunicaciones SMS / Privacy &amp; SMS Policy</h1>
            <p class="lead">Última actualización: 10 de diciembre de 2026 · Responsable: <strong>Coqui Cloud Dev Co.</strong> (<code>info@ramonrios.net</code>).</p>
            <div class="card-grid">
              <article class="card">
                <h3>1. Cero Venta de Datos y Almacenamiento Local</h3>
                <p>Esta plataforma estática <strong>no exige registro, no vende datos personales y no utiliza rastreadores publicitarios ni perfilado comercial</strong>. Tu progreso de flashcards y mejores puntuaciones del simulador se guardan únicamente en el almacenamiento local (<code>localStorage</code>) de tu propio navegador.</p>
              </article>
              <article class="card">
                <h3>2. Derechos de Privacidad (CPA / CCPA / Estatales)</h3>
                <p>Si te comunicas por correo electrónico o mediante el formulario de contacto en <code>ramonrios.net/contactus</code>, tienes derecho bajo la <strong>Colorado Privacy Act (CPA)</strong> y leyes estatales equivalentes a solicitar acceso, corrección, eliminación o exclusión de tus datos (respuesta en 45 días; derecho de apelación escribiendo a <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>).</p>
              </article>
              <article class="card">
                <h3>3. Cumplimiento TCPA y A2P 10DLC (SMS)</h3>
                <p>Si en algún momento te suscribes voluntariamente a alertas SMS de nuevos estados en <code>ramonrios.net</code>, pueden aplicar tarifas de mensajes y datos según tu operador. Responde <code>STOP</code> para cancelar o <code>HELP</code> para ayuda. <strong>Garantía estricta de no compartición:</strong> los números móviles y el consentimiento SMS jamás se venden ni comparten con terceros ni afiliados con fines promocionales.</p>
              </article>
              <article class="card">
                <h3>4. Analítica Anonimizada, Apoyo Voluntario y Menores (COPPA)</h3>
                <p>Usamos métricas agregadas y anonimizadas mediante <strong>Google Analytics 4</strong> (<code>G-CQ7K8LD3PY</code> con <code>anonymize_ip: true</code>) únicamente para medir qué estados requieren auditoría prioritaria y uso de botones externos (<code>.gov</code> y Buy Me a Coffee). Si decides apoyar voluntariamente en <a href="https://buymeacoffee.com/ramonriosjr" target="_blank" rel="noopener">buymeacoffee.com/ramonriosjr</a>, esa transacción ocurre externamente bajo la privacidad y cumplimiento PCI-DSS de dicha plataforma; este sitio jamás recopila ni almacena tarjetas de pago. No recopilamos deliberadamente datos de menores de 13 años conforme a COPPA.</p>
              </article>
            </div>
            """
        ),
        (
            "service-policies",
            "Políticas Editoriales, de Auditoría y Derechos de Autor",
            "Editorial Audit Policy, .gov source verification workflow, non-redistribution of copyrighted state/AAMVA manuals, and takedown policy.",
            """
            <h1>Políticas Editoriales, de Auditoría y Derechos de Autor</h1>
            <p class="lead">Cómo auditamos las 56 jurisdicciones y protegemos la precisión educativa y los derechos de propiedad intelectual.</p>
            <div class="card-grid">
              <article class="card">
                <h3>1. Dos Niveles Claros de Auditoría</h3>
                <p><strong>Auditado 1-a-1 (Verde):</strong> Jurisdicción verificada directamente contra el manual estatal vigente (con fecha exacta de verificación, banco de preguntas propio, escalera numérica y trampas locales).<br /><strong>Base Federal MUTCD (En cola):</strong> Activa con las 32 señales federales FHWA MUTCD y 36 preguntas universales mientras completamos su auditoría estatal.</p>
              </article>
              <article class="card">
                <h3>2. Respeto a Derechos de Autor Estatales y AAMVA</h3>
                <p>Aunque las leyes de tránsito y las formas de señales federales MUTCD son de dominio público o edictos gubernamentales no apropiables, varios manuales estatales y modelos AAMVA tienen derechos reservados. Por ello, <strong>las preguntas, glosarios y resúmenes de esta plataforma son redacción original</strong> y enlazamos directamente a los portales <code>.gov</code> oficiales.</p>
              </article>
              <article class="card">
                <h3>3. Correcciones y Retiro Inmediato (Takedown)</h3>
                <p>Si detectas un cambio legislativo en algún estado o eres representante de una agencia o titular de derechos solicitando actualización o retiro inmediato, contáctanos en <a href="mailto:info@ramonrios.net">info@ramonrios.net</a> o mediante GitHub Issues.</p>
              </article>
              <article class="card">
                <h3>4. Sin Garantía de Examen ni Cobros por Acceso</h3>
                <p>Todas las herramientas de estudio en línea son 100% gratuitas y jamás emitimos licencias ni certificados oficiales de escuelas de manejo. Las contribuciones externas vía <a href="https://buymeacoffee.com/ramonriosjr" target="_blank" rel="noopener">Buy Me a Coffee</a> son aportes voluntarios al creador para mantener el proyecto abierto.</p>
              </article>
            </div>
            """
        ),
        (
            "accessibility",
            "Declaración de Accesibilidad / Accessibility Statement",
            "ADA Title III and WCAG 2.1 Level AA digital accessibility commitment for Manual del Conductor en Español by Coqui Cloud Dev Co.",
            """
            <h1>Declaración de Accesibilidad / Accessibility Statement</h1>
            <p class="lead">Compromiso con la accesibilidad digital (<strong>ADA Title III / WCAG 2.1 Nivel AA</strong>) — <strong>Coqui Cloud Dev Co.</strong></p>
            <div class="card-grid">
              <article class="card">
                <h3>1. Estándar WCAG 2.1 Nivel AA</h3>
                <p>Diseñamos la plataforma con alto contraste en modo oscuro, tipografía legible, etiquetas ARIA en pestañas, botones y gráficos SVG de señales, y soporte completo de teclado (incluyendo <code>Tab</code>, <code>Enter</code> y <code>Espacio</code> para voltear flashcards).</p>
              </article>
              <article class="card">
                <h3>2. Asistencia y Comentarios (2 Días Hábiles)</h3>
                <p>Si tienes dificultades para acceder a cualquier simulador, señal o texto con lector de pantalla o teclado, escríbenos a <a href="mailto:info@ramonrios.net">info@ramonrios.net</a> o mediante <a href="https://ramonrios.net/contactus" target="_blank" rel="noopener">ramonrios.net/contactus</a>. Respondemos en un máximo de <strong>2 días hábiles</strong>.</p>
              </article>
            </div>
            """
        ),
    ]

    for slug, title, desc, body_inner in pages:
        out_dir = os.path.join(DOCS_DIR, slug)
        os.makedirs(out_dir, exist_ok=True)
        canon = f"{BASE_URL}/{slug}/"
        page_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} | Manual del Conductor en Español</title>
  <meta name="description" content="{html.escape(desc)}" />
  <meta name="author" content="Coqui Cloud Dev Co. · Ramon Rios Jr. (RamonRios.net)" />
  <meta name="theme-color" content="#071426" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{canon}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Manual del Conductor en Español · RamonRios.net" />
  <meta property="og:title" content="{html.escape(title)} | Manual del Conductor en Español" />
  <meta property="og:description" content="{html.escape(desc)}" />
  <meta property="og:url" content="{canon}" />
  <meta property="og:image" content="{BASE_URL}/social-preview.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(title)}" />
  <meta name="twitter:description" content="{html.escape(desc)}" />
  <meta name="twitter:image" content="{BASE_URL}/social-preview.png" />
{ga4_head_html()}
  <link rel="stylesheet" href="../assets/platform.css" />
</head>
<body>
  <div class="notice-bar">
    DOCUMENTACIÓN LEGAL Y CUMPLIMIENTO — <strong>Coqui Cloud Dev Co.</strong> · Plataforma Educativa Gratuita
  </div>
  <nav class="top-nav">
    <div class="container nav-inner">
      <a class="brand" href="../">← Mapa Nacional · <span>Legal &amp; Compliance</span></a>
      <div class="nav-links">
        <a href="../">Inicio (56)</a>
        <a href="../terms/">Terms</a>
        <a href="../privacy/">Privacy</a>
        <a href="../service-policies/">Editorial Policies</a>
        <a href="../accessibility/">Accessibility</a>
      </div>
    </div>
  </nav>
  <main class="panel-section" style="border-bottom:none;">
    <div class="container">
      {body_inner}
    </div>
  </main>
{footer_html("../")}
</body>
</html>
"""
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_html)
    print("Wrote 4 legal & compliance pages (terms, privacy, service-policies, accessibility)")


def build_sitemap():
    urls = [
        f"{BASE_URL}/",
        f"{BASE_URL}/utah/",
        f"{BASE_URL}/ohio/",
        f"{BASE_URL}/colorado/",
        f"{BASE_URL}/puerto-rico/",
        f"{BASE_URL}/terms/",
        f"{BASE_URL}/privacy/",
        f"{BASE_URL}/service-policies/",
        f"{BASE_URL}/accessibility/",
    ]
    items = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-10</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{'1.0' if u == BASE_URL + '/' else '0.8'}</priority>\n  </url>"
        for u in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    with open(os.path.join(DOCS_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    with open(os.path.join(DOCS_DIR, "CNAME"), "w", encoding="utf-8") as f:
        f.write("maneja.ramonrios.net\n")
    with open(os.path.join(DOCS_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n")
    print("Updated sitemap.xml, CNAME, and robots.txt")


if __name__ == "__main__":
    assert len(JURISDICTIONS) == 56, f"Expected 56 jurisdictions, got {len(JURISDICTIONS)}"
    build_national_map_html()
    build_subpages()
    build_legal_pages()
    build_sitemap()
