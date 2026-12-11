import html
import json
import math
import os
import urllib.parse
import urllib.request

REPO_DIR = r"C:\Users\localadmin\OneDrive - Coqui Cloud\Documents\GitHub\manual-del-conductor-espanol"
DOCS_DIR = os.path.join(REPO_DIR, "docs")
BASE_URL = "https://ramonriosjr.github.io/manual-del-conductor-espanol"
REPO_URL = "https://github.com/RamonRiosJr/manual-del-conductor-espanol"

ALBERS_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-albers-10m.json"
GEO_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json"

# ("39", "OH", "ohio", ...) -> Ohio updated to live status below
LIVE_STATES = {
    "utah": {
        "fips": "49",
        "badge": "✅ Utah 2026–2027 (115 págs. + Examen)",
        "map_status": "Disponible 115 págs. 1-a-1 + Examen",
        "nav_label": "Utah 2026–2027 (Disponible)",
    },
    "ohio": {
        "fips": "39",
        "badge": "✅ Ohio 2024 (55 págs. + Examen)",
        "map_status": "Disponible 55 págs. 1-a-1 + Examen",
        "nav_label": "Ohio 2024 (Disponible)",
    },
}
LIVE_FIPS = {v["fips"] for v in LIVE_STATES.values()}

# (fips, usps, slug, name_es, name_en, category, agency, agency_url, note_es)
JURISDICTIONS = [
    ("01", "AL", "alabama", "Alabama", "Alabama", "state", "Alabama Law Enforcement Agency (ALEA)", "https://www.alea.gov/dps/driver-license", "Aplica estándares federales MUTCD y REAL ID. Límites de velocidad en mph."),
    ("02", "AK", "alaska", "Alaska", "Alaska", "state", "Alaska Division of Motor Vehicles (DMV)", "https://doa.alaska.gov/dmv/", "Incluye conducción en clima extremo invernal, nieve/hielo y estándares MUTCD."),
    ("04", "AZ", "arizona", "Arizona", "Arizona", "state", "Arizona DOT Motor Vehicle Division (MVD)", "https://azdot.gov/mvd", "Aplica estándares MUTCD, alertas de inundaciones repentinas (monsoon) y REAL ID."),
    ("05", "AR", "arkansas", "Arkansas", "Arkansas", "state", "Arkansas DFA Driver Services", "https://www.dfa.arkansas.gov/driver-services/", "Aplica estándares MUTCD, AAMVA y REAL ID."),
    ("06", "CA", "california", "California", "California", "state", "California Department of Motor Vehicles (DMV)", "https://www.dmv.ca.gov", "Aplica estándares MUTCD, licencias AB 60 y REAL ID. Manual oficial también disponible en español en dmv.ca.gov."),
    ("08", "CO", "colorado", "Colorado", "Colorado", "state", "Colorado Division of Motor Vehicles (DMV)", "https://dmv.colorado.gov", "Incluye reglas de conducción en montaña, leyes de tracción invernal (I-70) y estándares MUTCD."),
    ("09", "CT", "connecticut", "Connecticut", "Connecticut", "state", "Connecticut Department of Motor Vehicles (DMV)", "https://portal.ct.gov/dmv", "Aplica estándares MUTCD y REAL ID."),
    ("10", "DE", "delaware", "Delaware", "Delaware", "state", "Delaware Division of Motor Vehicles (DMV)", "https://www.dmv.de.gov", "Aplica estándares MUTCD y REAL ID."),
    ("12", "FL", "florida", "Florida", "Florida", "state", "Florida Highway Safety and Motor Vehicles (FLHSMV)", "https://www.flhsmv.gov", "Aplica estándares MUTCD, leyes de Move Over y REAL ID."),
    ("13", "GA", "georgia", "Georgia", "Georgia", "state", "Georgia Department of Driver Services (DDS)", "https://dds.georgia.gov", "En Georgia el organismo de licencias es DDS (separado del registro vehicular)."),
    ("15", "HI", "hawai", "Hawái", "Hawaii", "state", "Hawaii County Driver Licensing / HDOT", "https://hidot.hawaii.gov", "Aplica estándares federales MUTCD y REAL ID; las licencias se tramitan a nivel de condado."),
    ("16", "ID", "idaho", "Idaho", "Idaho", "state", "Idaho Transportation Department (ITD) DMV", "https://itd.idaho.gov/dmv/", "Aplica estándares MUTCD y REAL ID (Star Card)."),
    ("17", "IL", "illinois", "Illinois", "Illinois", "state", "Illinois Secretary of State — Driver Services", "https://www.ilsos.gov", "Las licencias en Illinois las emite la Oficina del Secretario de Estado (SOS)."),
    ("18", "IN", "indiana", "Indiana", "Indiana", "state", "Indiana Bureau of Motor Vehicles (BMV)", "https://www.in.gov/bmv/", "Aplica estándares MUTCD y REAL ID."),
    ("19", "IA", "iowa", "Iowa", "Iowa", "state", "Iowa DOT Motor Vehicle Division", "https://iowadot.gov/mvd", "Aplica estándares MUTCD y REAL ID."),
    ("20", "KS", "kansas", "Kansas", "Kansas", "state", "Kansas Department of Revenue — Division of Vehicles", "https://www.ksrevenue.gov/dovindex.html", "Aplica estándares MUTCD y REAL ID."),
    ("21", "KY", "kentucky", "Kentucky", "Kentucky", "state", "Kentucky Transportation Cabinet — Drive.ky.gov", "https://drive.ky.gov", "Aplica estándares MUTCD y REAL ID."),
    ("22", "LA", "luisiana", "Luisiana", "Louisiana", "state", "Louisiana Office of Motor Vehicles (OMV)", "https://www.expresslane.org", "Aplica estándares MUTCD y REAL ID."),
    ("23", "ME", "maine", "Maine", "Maine", "state", "Maine Bureau of Motor Vehicles (BMV)", "https://www.maine.gov/sos/bmv/", "Aplica estándares MUTCD y REAL ID."),
    ("24", "MD", "maryland", "Maryland", "Maryland", "state", "Maryland Motor Vehicle Administration (MVA)", "https://mva.maryland.gov", "Aplica estándares MUTCD y REAL ID."),
    ("25", "MA", "massachusetts", "Massachusetts", "Massachusetts", "state", "Massachusetts Registry of Motor Vehicles (RMV)", "https://www.mass.gov/orgs/massachusetts-registry-of-motor-vehicles", "Incluye reglas específicas de rotondas (rotaries) y estándares MUTCD."),
    ("26", "MI", "michigan", "Míchigan", "Michigan", "state", "Michigan Secretary of State — Driver's License", "https://www.michigan.gov/sos", "Aplica estándares MUTCD y REAL ID."),
    ("27", "MN", "minnesota", "Minnesota", "Minnesota", "state", "Minnesota Driver and Vehicle Services (DVS)", "https://dps.mn.gov/divisions/dvs", "Aplica estándares MUTCD y REAL ID."),
    ("28", "MS", "misisipi", "Misisipi", "Mississippi", "state", "Mississippi Department of Public Safety — Driver Service", "https://www.driverservicebureau.dps.ms.gov", "Aplica estándares MUTCD y REAL ID."),
    ("29", "MO", "misuri", "Misuri", "Missouri", "state", "Missouri Department of Revenue — Driver Licensing", "https://dor.mo.gov/driver-license/", "Aplica estándares MUTCD y REAL ID."),
    ("30", "MT", "montana", "Montana", "Montana", "state", "Montana DOJ Motor Vehicle Division (MVD)", "https://dojmt.gov/driving/", "Aplica estándares MUTCD, conducción invernal y REAL ID."),
    ("31", "NE", "nebraska", "Nebraska", "Nebraska", "state", "Nebraska Department of Motor Vehicles (DMV)", "https://dmv.nebraska.gov", "Aplica estándares MUTCD y REAL ID."),
    ("32", "NV", "nevada", "Nevada", "Nevada", "state", "Nevada Department of Motor Vehicles (DMV)", "https://dmv.nv.gov", "Aplica estándares MUTCD, tarjetas de autorización para conducir (DAC) y REAL ID."),
    ("33", "NH", "nuevo-hampshire", "Nuevo Hampshire", "New Hampshire", "state", "New Hampshire Division of Motor Vehicles (DMV)", "https://www.dmv.nh.gov", "Aplica estándares MUTCD y REAL ID."),
    ("34", "NJ", "nueva-jersey", "Nueva Jersey", "New Jersey", "state", "New Jersey Motor Vehicle Commission (NJMVC)", "https://www.nj.gov/mvc/", "Aplica estándares MUTCD, licencias estándar y REAL ID."),
    ("35", "NM", "nuevo-mexico", "Nuevo México", "New Mexico", "state", "New Mexico Motor Vehicle Division (MVD)", "https://www.mvd.newmexico.gov", "Aplica estándares MUTCD y REAL ID."),
    ("36", "NY", "nueva-york", "Nueva York", "New York", "state", "New York State Department of Motor Vehicles (DMV)", "https://dmv.ny.gov", "Aplica estándares MUTCD, leyes Green Light y REAL ID."),
    ("37", "NC", "carolina-del-norte", "Carolina del Norte", "North Carolina", "state", "North Carolina Division of Motor Vehicles (NCDMV)", "https://www.ncdot.gov/dmv/", "Aplica estándares MUTCD y REAL ID."),
    ("38", "ND", "dakota-del-norte", "Dakota del Norte", "North Dakota", "state", "North Dakota DOT Driver License Division", "https://www.dot.nd.gov/divisions/driverslicense/", "Aplica estándares MUTCD y REAL ID."),
    ("39", "OH", "ohio", "Ohio", "Ohio", "state", "Ohio Bureau of Motor Vehicles (BMV)", "https://www.bmv.ohio.gov", "EDICIÓN COMPLETA DISPONIBLE (HSY 7607 10/24): 55 páginas 1-a-1, guía bilingüe (TIPIC/OVI), escalera numérica y examen interactivo de Ohio."),
    ("40", "OK", "oklahoma", "Oklahoma", "Oklahoma", "state", "Service Oklahoma (Driver License)", "https://oklahoma.gov/service.html", "Aplica estándares MUTCD y REAL ID."),
    ("41", "OR", "oregon", "Oregón", "Oregon", "state", "Oregon Driver and Motor Vehicle Services (DMV)", "https://www.oregon.gov/odot/dmv/", "Aplica estándares MUTCD y REAL ID."),
    ("42", "PA", "pensilvania", "Pensilvania", "Pennsylvania", "state", "Pennsylvania DOT Driver and Vehicle Services (PennDOT)", "https://www.pa.gov/agencies/dmv.html", "Aplica estándares MUTCD y REAL ID."),
    ("44", "RI", "rhode-island", "Rhode Island", "Rhode Island", "state", "Rhode Island Division of Motor Vehicles (DMV)", "https://dmv.ri.gov", "Aplica estándares MUTCD y REAL ID."),
    ("45", "SC", "carolina-del-sur", "Carolina del Sur", "South Carolina", "state", "South Carolina Department of Motor Vehicles (SCDMV)", "https://www.scdmvonline.com", "Aplica estándares MUTCD y REAL ID."),
    ("46", "SD", "dakota-del-sur", "Dakota del Sur", "South Dakota", "state", "South Dakota DPS Driver Licensing", "https://dps.sd.gov/driver-licensing", "Aplica estándares MUTCD y REAL ID."),
    ("47", "TN", "tennessee", "Tennessee", "Tennessee", "state", "Tennessee Department of Safety & Homeland Security", "https://www.tn.gov/safety/driver-services.html", "Aplica estándares MUTCD y REAL ID."),
    ("48", "TX", "texas", "Texas", "Texas", "state", "Texas Department of Public Safety (DPS)", "https://www.dps.texas.gov/section/driver-license", "En Texas las licencias las maneja DPS (separado de TxDMV para placas/títulos)."),
    ("49", "UT", "utah", "Utah", "Utah", "state", "Utah Driver License Division (DLD)", "https://dld.utah.gov", "EDICIÓN COMPLETA DISPONIBLE (2026–2027): 115 páginas 1-a-1, 125 señales, puente bilingüe y examen interactivo."),
    ("50", "VT", "vermont", "Vermont", "Vermont", "state", "Vermont Department of Motor Vehicles (DMV)", "https://dmv.vermont.gov", "Aplica estándares MUTCD y REAL ID."),
    ("51", "VA", "virginia", "Virginia", "Virginia", "state", "Virginia Department of Motor Vehicles (DMV)", "https://www.dmv.virginia.gov", "Aplica estándares MUTCD y REAL ID."),
    ("53", "WA", "washington", "Washington", "Washington", "state", "Washington State Department of Licensing (DOL)", "https://dol.wa.gov", "En el estado de Washington el organismo oficial es DOL (Department of Licensing)."),
    ("54", "WV", "virginia-occidental", "Virginia Occidental", "West Virginia", "state", "West Virginia Division of Motor Vehicles (DMV)", "https://transportation.wv.gov/dmv/", "Aplica estándares MUTCD y REAL ID."),
    ("55", "WI", "wisconsin", "Wisconsin", "Wisconsin", "state", "Wisconsin DOT Division of Motor Vehicles (DMV)", "https://wisconsindot.gov/Pages/dmv/", "Aplica estándares MUTCD y REAL ID."),
    ("56", "WY", "wyoming", "Wyoming", "Wyoming", "state", "Wyoming DOT Driver Services", "https://www.dot.state.wy.us/driverservices", "Aplica estándares MUTCD, conducción con viento lateral/nieve y REAL ID."),
    ("11", "DC", "washington-dc", "Washington, D.C.", "District of Columbia", "district", "DC Department of Motor Vehicles (DC DMV)", "https://dmv.dc.gov", "Distrito federal: aplica estándares MUTCD, prioridad peatonal estricta y REAL ID."),
    ("72", "PR", "puerto-rico", "Puerto Rico", "Puerto Rico", "territory", "DTOP / CESCO (Transportación y Obras Públicas)", "https://cesco.pr.gov", "Aplica formas/colores federales MUTCD y REAL ID, con leyendas en español (PARE, CEDA), límites en mph, postes kilométricos en km y vocabulario local (paseo = acotamiento/shoulder; encintado = bordillo/curb)."),
    ("78", "VI", "islas-virgenes", "Islas Vírgenes de EE. UU.", "U.S. Virgin Islands", "territory", "USVI Bureau of Motor Vehicles (BMV)", "https://bmv.vi.gov", "Territorio de EE. UU. que aplica señales MUTCD, límites en mph y REAL ID, con la particularidad única en EE. UU. de conducir por el carril IZQUIERDO."),
    ("66", "GU", "guam", "Guam", "Guam", "territory", "Guam Dept. of Revenue & Taxation — Motor Vehicle Div.", "https://www.guamtax.com", "Territorio de EE. UU. bajo estándares MUTCD, conducción por la derecha, límites en mph y REAL ID."),
    ("69", "MP", "islas-marianas-del-norte", "Islas Marianas del Norte", "Northern Mariana Islands", "territory", "CNMI DPS Bureau of Motor Vehicles", "https://dps.gov.mp", "Estado Libre Asociado (CNMI) bajo estándares MUTCD, conducción por la derecha y REAL ID."),
    ("60", "AS", "samoa-americana", "Samoa Americana", "American Samoa", "territory", "ASG Dept. of Public Safety — Office of Motor Vehicles", "https://www.americansamoa.gov", "Territorio de EE. UU. que sigue señalización MUTCD y límites de velocidad en mph."),
]

BY_FIPS = {row[0]: row for row in JURISDICTIONS}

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


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "manual-del-conductor-site-gen/1.0"})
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
        key=lambda g: (1 if g.get("id") in LIVE_FIPS else 0, g.get("id", ""))
    )

    for geom in ordered_geoms:
        fips = geom.get("id")
        if fips not in BY_FIPS:
            continue
        _, usps, slug, name_es, name_en, cat, agency, agency_url, note_es = BY_FIPS[fips]
        rings = geom_to_rings(geom, a_arcs)
        d = rings_to_svg_path(rings, min_dist=1.1)
        if not d:
            continue

        is_live = slug in LIVE_STATES
        cls = "map-state live" if is_live else "map-state"
        status_label = LIVE_STATES[slug]["map_status"] if is_live else "Guía MUTCD + Solicitar traducción"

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
        lcls = "map-label live-label" if is_live else "map-label"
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
        _, usps, slug, name_es, name_en, cat, agency, agency_url, note_es = BY_FIPS[fips]
        geom = geo_by_fips.get(fips)
        if geom:
            rings = geom_to_rings(geom, g_arcs)
            mini_svg = build_territory_mini_svg(rings, usps, is_live=False)
        else:
            mini_svg = ""
        badge_txt = "Territorio EE. UU." if cat == "territory" else "Distrito Federal"
        territory_cards.append(
            f'<a href="./{slug}/" class="terr-card" data-name="{html.escape(name_es)}" data-code="{usps}" data-agency="{html.escape(agency)}">'
            f'  <div class="terr-top"><span class="terr-code">{usps}</span><span class="terr-kind">{badge_txt}</span></div>'
            f'  {mini_svg}'
            f'  <div class="terr-name">{html.escape(name_es)}</div>'
            f'  <div class="terr-agency">{html.escape(agency)}</div>'
            f'</a>'
        )

    sorted_jurs = sorted(
        JURISDICTIONS,
        key=lambda r: (
            0 if r[2] == "utah" else (1 if r[2] == "ohio" else (2 if r[2] == "puerto-rico" else (3 if r[5] in ("territory", "district") else 4))),
            r[3]
        )
    )
    dir_cards = []
    for fips, usps, slug, name_es, name_en, cat, agency, agency_url, note_es in sorted_jurs:
        is_live = slug in LIVE_STATES
        cat_key = "live" if is_live else ("terr" if cat in ("territory", "district") else "state")
        badge = LIVE_STATES[slug]["badge"] if is_live else ("🏝️ Territorio / D.C. (MUTCD)" if cat in ("territory", "district") else "Guía MUTCD + Solicitar")
        card_cls = "dir-card is-live" if is_live else "dir-card"
        tags = f"{name_es} {name_en} {usps} {slug} {agency} {cat}".lower()
        dir_cards.append(
            f'<a href="./{slug}/" class="{card_cls}" data-cat="{cat_key}" data-live="{"1" if is_live else "0"}" data-tags="{html.escape(tags)}">'
            f'  <div class="dir-head"><strong>{html.escape(name_es)}</strong><span class="dir-code">{usps}</span></div>'
            f'  <div class="dir-agency">{html.escape(agency)}</div>'
            f'  <div class="dir-badge">{badge}</div>'
            f'</a>'
        )

    page_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Manual del Conductor en Español — Mapa Interactivo de EE. UU., Puerto Rico y Territorios</title>
  <meta name="description" content="Mapa interactivo de los 50 estados de EE. UU., Washington D.C., Puerto Rico y todos los territorios donde aplican estándares viales DMV/MUTCD. Utah 2026–2027 disponible gratis página por página (115 págs.) con señales, patrones y examen de práctica. Por Ramon Rios Jr. (RamonRios.net)." />
  <meta name="keywords" content="Manual del Conductor en Español, Mapa DMV Estados Unidos Español, Manual del Conductor Puerto Rico CESCO DTOP, Utah Driver Handbook Spanish PDF, examen de manejo en español Estados Unidos, DMV español por estado, Ramon Rios Jr, RamonRios.net" />
  <meta name="author" content="Ramon Rios Jr. (RamonRios.net)" />
  <meta name="robots" content="index, follow" />
  <link rel="canonical" href="{BASE_URL}/" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Manual del Conductor en Español · RamonRios.net" />
  <meta property="og:title" content="Manual del Conductor en Español — Mapa de EE. UU., Puerto Rico y Territorios" />
  <meta property="og:description" content="Haz clic en tu estado o territorio (50 estados + Puerto Rico + D.C. + Islas Vírgenes + Guam + CNMI + Samoa Americana). Utah 2026–2027 completo ya disponible gratis." />
  <meta property="og:url" content="{BASE_URL}/" />
  <meta property="og:image" content="{BASE_URL}/social-preview.png" />
  <meta property="og:image:width" content="1280" />
  <meta property="og:image:height" content="640" />
  <meta property="og:locale" content="es_US" />
  <meta property="og:locale:alternate" content="en_US" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Manual del Conductor en Español — Mapa Interactivo de EE. UU. y Puerto Rico" />
  <meta name="twitter:description" content="50 estados + Puerto Rico + territorios bajo estándares DMV/MUTCD. Utah 2026–2027 completo gratis. Por Ramon Rios Jr. (RamonRios.net)." />
  <meta name="twitter:image" content="{BASE_URL}/social-preview.png" />

  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@graph": [
      {{
        "@type": "WebSite",
        "name": "Manual del Conductor en Español (EE. UU., Puerto Rico y Territorios)",
        "url": "{BASE_URL}/",
        "inLanguage": ["es", "en"],
        "publisher": {{
          "@type": "Person",
          "name": "Ramon Rios Jr.",
          "url": "https://ramonrios.net",
          "email": "info@ramonrios.net",
          "jobTitle": "Enterprise Systems Architect & Latino Tech Community Leader",
          "sameAs": [
            "https://ramonrios.net",
            "https://ramonrios.net/blog",
            "https://github.com/RamonRiosJr",
            "https://www.linkedin.com/in/ramon-rios-a8ba3035/"
          ]
        }}
      }},
      {{
        "@type": "CollectionPage",
        "name": "Mapa Interactivo de Manuales del Conductor en Español (56 Jurisdicciones de EE. UU.)",
        "url": "{BASE_URL}/",
        "description": "Directorio interactivo por estado y territorio estadounidense donde aplican las normas federales MUTCD / AAMVA.",
        "hasPart": [
          {{
            "@type": "Book",
            "name": "Manual del Conductor de Utah 2026–2027 en Español",
            "url": "{BASE_URL}/utah/",
            "numberOfPages": 115,
            "isAccessibleForFree": true
          }},
          {{
            "@type": "Book",
            "name": "Manual del Conductor de Ohio 2024 en Español",
            "url": "{BASE_URL}/ohio/",
            "numberOfPages": 55,
            "isAccessibleForFree": true
          }}
        ]
      }}
    ]
  }}
  </script>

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
    .nav-links {{ display: flex; gap: 16px; flex-wrap: wrap; font-size: 0.9rem; font-weight: 600; }}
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
    .hero-sub {{ margin: 0 0 18px; font-size: 1.02rem; color: var(--muted); max-width: 880px; }}
    .cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 22px; }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 11px 18px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.93rem;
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
      box-shadow: 0 8px 22px rgba(16, 185, 129, 0.28);
    }}
    .btn-primary {{
      background: linear-gradient(135deg, #2563eb, #1d4ed8);
      color: #ffffff;
      border-color: #60a5fa;
    }}
    .btn-secondary {{
      background: var(--bg-card);
      color: #e2e8f0;
      border-color: var(--border);
    }}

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
      font-size: 0.88rem;
      color: #fde68a;
      font-weight: 600;
      min-width: 280px;
    }}
    .us-svg {{
      width: 100%;
      height: auto;
      display: block;
      max-height: 540px;
      user-select: none;
    }}
    .map-state path {{
      fill: #163a6b;
      stroke: #0b1b33;
      stroke-width: 1.1;
      transition: fill 0.15s ease, stroke 0.15s ease;
      cursor: pointer;
    }}
    .map-state:hover path,
    .map-state:focus path {{
      fill: #2563eb;
      stroke: #93c5fd;
      stroke-width: 1.6;
    }}
    .map-state.live path {{
      fill: #059669;
      stroke: #fde68a;
      stroke-width: 2.1;
    }}
    .map-state.live:hover path,
    .map-state.live:focus path {{
      fill: #10b981;
      stroke: #ffffff;
      stroke-width: 2.4;
    }}
    .map-label {{
      fill: #cbd5e1;
      font-size: 10.5px;
      font-weight: 700;
      text-anchor: middle;
      dominant-baseline: central;
      pointer-events: none;
    }}
    .map-label.live-label {{
      fill: #ffffff;
      font-size: 12px;
      font-weight: 900;
    }}

    .terr-heading {{
      margin: 18px 0 10px;
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .terr-heading strong {{ color: #ffffff; font-size: 1rem; }}
    .terr-heading span {{ color: var(--subtle); font-size: 0.84rem; }}
    .terr-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(168px, 1fr));
      gap: 11px;
    }}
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
    .terr-card:hover {{
      transform: translateY(-2px);
      border-color: #60a5fa;
      background: #163a6b;
    }}
    .terr-top {{
      width: 100%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 4px;
    }}
    .terr-code {{ font-weight: 900; color: #fde68a; font-size: 0.85rem; }}
    .terr-kind {{ font-size: 0.7rem; color: #93c5fd; font-weight: 700; }}
    .territory-svg {{ width: 100%; max-width: 132px; height: 58px; margin: 2px 0 4px; }}
    .terr-name {{ font-weight: 800; color: #ffffff; font-size: 0.9rem; line-height: 1.25; }}
    .terr-agency {{ font-size: 0.74rem; color: var(--subtle); margin-top: 3px; line-height: 1.3; }}

    section {{ padding: 40px 0; border-bottom: 1px solid var(--border); }}
    h2 {{
      margin: 0 0 10px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 1.65rem;
      color: #ffffff;
    }}
    .section-lead {{ margin: 0 0 20px; color: var(--muted); max-width: 820px; }}

    .filter-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 16px;
    }}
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
    .f-btn {{
      padding: 9px 13px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: var(--bg-elev);
      color: var(--muted);
      font-weight: 700;
      font-size: 0.85rem;
      cursor: pointer;
    }}
    .f-btn.active {{
      background: #2563eb;
      border-color: #60a5fa;
      color: #ffffff;
    }}
    .dir-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(245px, 1fr));
      gap: 11px;
    }}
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
    .dir-card.is-live {{
      background: rgba(6, 78, 59, 0.38);
      border-color: rgba(52, 211, 153, 0.65);
    }}
    .dir-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
    .dir-head strong {{ color: #ffffff; font-size: 0.98rem; }}
    .dir-code {{ font-weight: 800; color: var(--gold); font-size: 0.84rem; }}
    .dir-agency {{ font-size: 0.8rem; color: var(--subtle); margin: 5px 0 8px; line-height: 1.35; }}
    .dir-badge {{ font-size: 0.78rem; font-weight: 700; color: #93c5fd; }}
    .dir-card.is-live .dir-badge {{ color: #6ee7b7; }}

    .card-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(255px, 1fr));
      gap: 15px;
    }}
    .card {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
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

    footer {{ padding: 34px 0 46px; color: var(--subtle); font-size: 0.9rem; }}
    .footer-grid {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 18px; align-items: center; }}
  </style>
</head>
<body>
  <div class="notice-bar">
    TRADUCCIÓN COMUNITARIA NO OFICIAL · GRATUITA · SIN FINES DE LUCRO — 50 Estados, Puerto Rico, D.C. y Territorios bajo estándares viales de EE. UU.
  </div>

  <nav class="top-nav">
    <div class="container nav-inner">
      <a class="brand" href="./">Manual del Conductor <span>en Español</span></a>
      <div class="nav-links">
        <a href="#mapa">Mapa Interactivo</a>
        <a href="#territorios">Puerto Rico y Territorios</a>
        <a href="#directorio">Directorio (56)</a>
        <a href="./utah/">Utah 2026–2027 (Disponible)</a>
        <a href="./ohio/">Ohio 2024 (Disponible)</a>
        <a href="#comunidad">Blog y Suscripción</a>
      </div>
    </div>
  </nav>

  <header class="hero">
    <div class="container">
      <span class="pill">50 Estados + Washington D.C. + Puerto Rico + Territorios de EE. UU.</span>
      <h1>Mapa Interactivo del Manual del Conductor en Español</h1>
      <p class="hero-sub">
        Haz clic en cualquier estado, en <strong>Puerto Rico</strong> o en cualquier territorio estadounidense donde aplican los estándares federales de tránsito (<strong>MUTCD / AAMVA / DMV</strong>) para abrir su subpágina dedicada, agencia oficial y recursos de estudio en español.
      </p>
      <div class="cta-row">
        <a class="btn btn-live" href="./utah/">✅ Abrir Utah 2026–2027 (115 págs. + Examen)</a>
        <a class="btn btn-live" href="./ohio/">✅ Abrir Ohio 2024 (55 págs. + Examen)</a>
        <a class="btn btn-primary" href="./puerto-rico/">Ver Puerto Rico (DTOP / CESCO)</a>
        <a class="btn btn-secondary" href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirme a Nuevos Estados y Blogs</a>
      </div>

      <div id="mapa" class="map-shell">
        <div class="map-topbar">
          <div class="legend">
            <span class="legend-item"><span class="swatch live"></span> Edición Completa 1-a-1 + Quiz (Utah, Ohio)</span>
            <span class="legend-item"><span class="swatch up"></span> Subpágina Oficial + Guía MUTCD + Solicitar Traducción</span>
          </div>
          <div id="mapReadout" class="map-readout">
            Pasa o toca cualquier estado: clic abre su subpágina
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
          <span>Haz clic en cualquiera para abrir su subpágina con agencia oficial y particularidades locales</span>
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
          Busca por nombre en español, inglés, siglas (<code>UT</code>, <code>PR</code>, <code>TX</code>, <code>CO</code>, <code>VI</code>, <code>GU</code>) o agencia oficial. Cada tarjeta abre la subpágina dedicada de esa jurisdicción.
        </p>
        <div class="filter-bar">
          <input type="search" id="dirSearch" class="search-input" placeholder="Buscar estado o territorio (ej. Utah, Puerto Rico, Texas, Colorado, California, Guam)..." aria-label="Buscar estado o territorio" />
          <button type="button" class="f-btn active" data-filter="all">Todos (56)</button>
          <button type="button" class="f-btn" data-filter="live">Disponible Ahora (2)</button>
          <button type="button" class="f-btn" data-filter="terr">Puerto Rico, D.C. y Territorios (6)</button>
          <button type="button" class="f-btn" data-filter="state">50 Estados</button>
        </div>
        <div id="dirGrid" class="dir-grid">
          {"".join(dir_cards)}
        </div>
      </div>
    </section>

    <section id="estandares">
      <div class="container">
        <h2>¿Qué Estándares Viales Comparten Todo EE. UU., Puerto Rico y los Territorios?</h2>
        <p class="section-lead">
          Aunque cada jurisdicción tiene su propia agencia y límites particulares, todas siguen las normas federales <strong>MUTCD</strong> (señalización) y <strong>AAMVA / REAL ID</strong>:
        </p>
        <div class="card-grid">
          <article class="card">
            <h3>1. Formas y Colores Universales (MUTCD)</h3>
            <p>Octágono rojo = Alto (<code>STOP</code> / <code>PARE</code>), triángulo invertido = Ceda (<code>YIELD</code> / <code>CEDA</code>), círculo amarillo = Cruce de ferrocarril (<code>RR</code>), diamante naranja = Obras, pentágono = Zona escolar.</p>
          </article>
          <article class="card">
            <h3>2. Código de Líneas del Pavimento</h3>
            <p>Línea <strong>amarilla</strong> separa tráfico en sentidos opuestos; línea <strong>blanca</strong> separa carriles en la misma dirección; línea discontinua permite rebasar y línea sólida prohíbe cruzar.</p>
          </article>
          <article class="card">
            <h3>3. Qué Cambia por Estado o Territorio</h3>
            <p>El límite de alcohol (ej. <code>0.05%</code> en Utah vs <code>0.08%</code> en otros), tiempos de direccional, edad para permisos juveniles, carril izquierdo en Islas Vírgenes o señales en español y km en Puerto Rico.</p>
          </article>
          <article class="card">
            <h3>4. Ejemplo Completo en Vivo: Utah</h3>
            <p>Explora la edición de referencia de <strong>Utah 2026–2027</strong> con 115 páginas 1-a-1, puente bilingüe de traducción, 6 patrones maestros y quiz interactivo de 13 preguntas.</p>
            <p><a href="./utah/">Abrir Subpágina de Utah →</a></p>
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
            Arquitecto de Sistemas Empresariales, Ingeniero Puertorriqueño y Líder Tecnológico Comunitario en Utah. Creo herramientas gratuitas, sistemas de inteligencia artificial gobernados por humanos y recursos educativos abiertos para empoderar a nuestra comunidad latina en todo Estados Unidos y Puerto Rico.
          </p>
          <div class="cta-row" style="margin: 0;">
            <a class="btn btn-primary" href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirme a Blogs y Nuevos Manuales</a>
            <a class="btn btn-secondary" href="https://ramonrios.net/blog" target="_blank" rel="noopener">Leer Blog en RamonRios.net</a>
            <a class="btn btn-secondary" href="https://ramonrios.net/showcase" target="_blank" rel="noopener">Ver Proyectos en Vivo</a>
            <a class="btn btn-secondary" href="{REPO_URL}/subscription" target="_blank" rel="noopener">Seguir Releases en GitHub</a>
          </div>
        </div>

        <h3 style="margin: 0 0 14px; font-size: 1.2rem; color: #ffffff;">Artículos Destacados en <a href="https://ramonrios.net/blog" target="_blank" rel="noopener">RamonRios.net/blog</a></h3>
        <div class="card-grid">
          <article class="card">
            <div>
              <h3>Scaling Content 6x With Human-Governed AI Pipelines</h3>
              <p>Cómo construir flujos de IA de alto volumen sin perder rigor, verificación humana ni calidad editorial.</p>
            </div>
            <p><a href="https://ramonrios.net/blog/ai-systems-field-notes-3/scaling-content-6x-with-human-governed-ai-pipelines-173" target="_blank" rel="noopener">Leer artículo en RamonRios.net →</a></p>
          </article>
          <article class="card">
            <div>
              <h3>Inside Coqui LifeOS: Turning Odoo Into a Second Brain</h3>
              <p>Arquitectura de un sistema cognitivo y operativo para organizar memoria, salud y seguimiento diario.</p>
            </div>
            <p><a href="https://ramonrios.net/blog/ai-systems-field-notes-3/inside-coqui-lifeos-turning-odoo-into-a-second-brain-146" target="_blank" rel="noopener">Leer artículo en RamonRios.net →</a></p>
          </article>
          <article class="card">
            <div>
              <h3>Killing the Hardcoded Resume With CoquiCareer on Odoo</h3>
              <p>Cómo transformar logros técnicos reales en evidencia verificada para oportunidades profesionales.</p>
            </div>
            <p><a href="https://ramonrios.net/blog/ai-systems-field-notes-3/killing-the-hardcoded-resume-with-coquicareer-on-odoo-147" target="_blank" rel="noopener">Leer artículo en RamonRios.net →</a></p>
          </article>
          <article class="card">
            <div>
              <h3>Zero-Dollar Sovereign 3-2-1-1-0 Disaster Recovery</h3>
              <p>Cómo diseñar respaldos soberanos y resilientes sin gastar de más en licencias en la nube.</p>
            </div>
            <p><a href="https://ramonrios.net/blog/security-devops-forensics-2/zero-dollar-sovereign-3-2-1-1-0-disaster-recovery-161" target="_blank" rel="noopener">Leer artículo en RamonRios.net →</a></p>
          </article>
        </div>
      </div>
    </section>

    <section id="aviso-legal" style="border-bottom: none;">
      <div class="container">
        <div class="disclaimer-box">
          <h3>Aviso Legal y Descargo de Responsabilidad / Legal Disclaimer</h3>
          <p><strong>Español:</strong> Traducción comunitaria y directorio educativo no oficial, independiente y gratuito sin fines de lucro. Sin afiliación con ningún gobierno estatal, territorial ni federal (DPS, DLD, DMV, DOT, DTOP/CESCO ni AAMVA). En caso de discrepancia siempre prevalecen el manual oficial y la ley vigente de cada jurisdicción. <strong>Prohibida su venta.</strong> Consultas o retiro inmediato: <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>.</p>
          <p><strong>English:</strong> Unofficial, independent, free non-commercial Spanish educational hub. Not affiliated with any U.S. state, territorial, or federal agency (DMV, DLD, DPS, DOT, DTOP/CESCO, or AAMVA). Official agency handbooks and statutes always govern. <strong>Not for sale.</strong> Inquiries or takedown requests: <a href="mailto:info@ramonrios.net">info@ramonrios.net</a>.</p>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="container">
      <div class="footer-grid">
        <div>
          <strong style="color: #f8fafc;">Ramon Rios Jr.</strong> · <a href="https://ramonrios.net" target="_blank" rel="noopener">RamonRios.net</a> · <a href="mailto:info@ramonrios.net">info@ramonrios.net</a> · 385-630-3100
        </div>
        <div>
          <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub Repo</a> ·
          <a href="https://ramonrios.net/blog" target="_blank" rel="noopener">Blog</a> ·
          <a href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirse / Contacto</a> ·
          <a href="https://www.linkedin.com/in/ramon-rios-a8ba3035/" target="_blank" rel="noopener">LinkedIn</a>
        </div>
      </div>
    </div>
  </footer>

  <script>
    (function () {{
      const readout = document.getElementById("mapReadout");
      const defaultMsg = "Pasa o toca cualquier estado: clic abre su subpágina";
      document.querySelectorAll(".map-state, .terr-card").forEach((el) => {{
        const update = () => {{
          const nm = el.dataset.name || "";
          const cd = el.dataset.code || "";
          const ag = el.dataset.agency || "";
          const st = el.dataset.status || "Clic para abrir subpágina";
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
            (activeFilter === "terr" && cat === "terr") ||
            (activeFilter === "state" && (cat === "state" || isLive));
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
    for fips, usps, slug, name_es, name_en, cat, agency, agency_url, note_es in JURISDICTIONS:
        if slug in LIVE_STATES:
            continue
        sub_dir = os.path.join(DOCS_DIR, slug)
        os.makedirs(sub_dir, exist_ok=True)

        robots = "index, follow" if slug == "puerto-rico" else "noindex, follow"
        cat_label = "Territorio de EE. UU." if cat == "territory" else ("Distrito Federal" if cat == "district" else "Estado de EE. UU.")
        issue_title = urllib.parse.quote(f"[Nuevo Estado] {name_es} ({usps})")
        issue_url = f"{REPO_URL}/issues/new?template=request-state.md&title={issue_title}"
        canon = f"{BASE_URL}/{slug}/"

        sub_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Manual del Conductor de {html.escape(name_es)} ({usps}) en Español | Estándares DMV / MUTCD</title>
  <meta name="description" content="Guía en español y enlace oficial para el examen de conducir en {html.escape(name_es)} ({html.escape(name_en)} — {html.escape(agency)}). Estándares federales MUTCD, diccionario bilingüe y solicitud de traducción 1-a-1. Por Ramon Rios Jr. (RamonRios.net)." />
  <meta name="author" content="Ramon Rios Jr. (RamonRios.net)" />
  <meta name="robots" content="{robots}" />
  <link rel="canonical" href="{canon}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="Manual del Conductor de {html.escape(name_es)} ({usps}) en Español" />
  <meta property="og:description" content="Agencia oficial ({html.escape(agency)}), notas clave de manejo, estándares MUTCD en español y acceso al proyecto comunitario RamonRios.net." />
  <meta property="og:url" content="{canon}" />
  <meta property="og:image" content="{BASE_URL}/social-preview.png" />
  <style>
    :root {{
      --bg: #071426;
      --bg-elev: #0c213d;
      --bg-card: #102a4c;
      --border: rgba(147, 197, 253, 0.22);
      --text: #f1f5f9;
      --muted: #cbd5e1;
      --subtle: #94a3b8;
      --gold: #e2b857;
      --maxw: 1080px;
    }}
    * {{ box-sizing: border-box; }}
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
    .brand {{ font-weight: 800; color: #ffffff; font-size: 0.96rem; }}
    .brand span {{ color: var(--gold); }}
    .nav-links {{ display: flex; gap: 16px; flex-wrap: wrap; font-size: 0.9rem; font-weight: 600; }}
    .nav-links a {{ color: var(--muted); }}
    .hero {{ padding: 40px 0 32px; border-bottom: 1px solid var(--border); }}
    .pill {{
      display: inline-block;
      padding: 5px 14px;
      border-radius: 999px;
      background: rgba(59, 130, 246, 0.16);
      border: 1px solid rgba(147, 197, 253, 0.4);
      color: #fde68a;
      font-size: 0.77rem;
      font-weight: 700;
      text-transform: uppercase;
      margin-bottom: 12px;
    }}
    h1 {{
      margin: 0 0 12px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(1.85rem, 3.6vw, 2.65rem);
      line-height: 1.14;
      color: #ffffff;
    }}
    .lead {{ color: var(--muted); font-size: 1.03rem; max-width: 820px; margin: 0 0 20px; }}
    .cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 11px 18px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 0.93rem;
      border: 1px solid transparent;
      text-decoration: none !important;
    }}
    .btn-primary {{ background: linear-gradient(135deg, #2563eb, #1d4ed8); color: #ffffff; border-color: #60a5fa; }}
    .btn-live {{ background: linear-gradient(135deg, #059669, #047857); color: #ffffff; border-color: #34d399; }}
    .btn-secondary {{ background: var(--bg-card); color: #e2e8f0; border-color: var(--border); }}
    .info-box {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-left: 5px solid var(--gold);
      border-radius: 12px;
      padding: 18px 20px;
      margin-top: 16px;
    }}
    .info-box strong {{ color: #fde68a; }}
    section {{ padding: 36px 0; border-bottom: 1px solid var(--border); }}
    h2 {{ font-family: Georgia, "Times New Roman", serif; font-size: 1.55rem; margin: 0 0 10px; color: #ffffff; }}
    .card-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(245px, 1fr)); gap: 15px; }}
    .card {{
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
    }}
    .card h3 {{ margin: 0 0 8px; font-size: 1.02rem; color: #93c5fd; }}
    .card p {{ margin: 0; font-size: 0.91rem; color: var(--muted); }}
    footer {{ padding: 32px 0 42px; color: var(--subtle); font-size: 0.9rem; }}
    .footer-grid {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px; }}
  </style>
</head>
<body>
  <div class="notice-bar">
    TRADUCCIÓN Y GUÍA COMUNITARIA NO OFICIAL · GRATUITA — Sitio oficial de {html.escape(name_es)}: <a href="{html.escape(agency_url)}" target="_blank" rel="noopener">{html.escape(agency_url)}</a>
  </div>

  <nav class="top-nav">
    <div class="container nav-inner">
      <a class="brand" href="../">← Mapa EE. UU. y Puerto Rico · <span>{html.escape(name_es)} ({usps})</span></a>
      <div class="nav-links">
        <a href="../">Mapa Interactivo</a>
        <a href="../utah/">Ver Utah 2026–2027 (Completo)</a>
        <a href="https://ramonrios.net/blog" target="_blank" rel="noopener">Blog RamonRios.net</a>
        <a href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirse</a>
      </div>
    </div>
  </nav>

  <header class="hero">
    <div class="container">
      <span class="pill">{cat_label} · Código {usps} · Estándares MUTCD / AAMVA</span>
      <h1>Manual del Conductor de {html.escape(name_es)} ({usps}) en Español</h1>
      <p class="lead">
        Subpágina dedicada para residentes hispanohablantes en <strong>{html.escape(name_es)}</strong> ({html.escape(name_en)}). La traducción completa página por página (1-a-1) de esta jurisdicción está en nuestra lista comunitaria de próximos lanzamientos; mientras tanto, aquí tienes su agencia oficial y los patrones universales de EE. UU. para estudiar.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="{html.escape(agency_url)}" target="_blank" rel="noopener">Ir al Sitio Oficial ({html.escape(agency)})</a>
        <a class="btn btn-secondary" href="{issue_url}" target="_blank" rel="noopener">Solicitar / Priorizar Traducción 1-a-1 de {html.escape(name_es)}</a>
        <a class="btn btn-live" href="../utah/">Estudiar con Referencia Completa: Utah 2026–2027 →</a>
        <a class="btn btn-secondary" href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirme para Aviso Cuando Salga</a>
      </div>

      <div class="info-box">
        <p style="margin: 0;"><strong>Nota clave para {html.escape(name_es)} ({usps}):</strong> {html.escape(note_es)}</p>
      </div>
    </div>
  </header>

  <main>
    <section>
      <div class="container">
        <h2>Patrones Universales de EE. UU. (MUTCD) Aplicables en {html.escape(name_es)}</h2>
        <div class="card-grid">
          <article class="card">
            <h3>1. Formas y Colores de Señales</h3>
            <p>Octágono rojo = Alto (<code>STOP</code> / <code>PARE</code>) · Triángulo invertido = Ceda (<code>YIELD</code> / <code>CEDA</code>) · Círculo amarillo = Tren (<code>RR</code>) · Diamante amarillo = Advertencia · Naranja = Obras · Pentágono = Escuela.</p>
          </article>
          <article class="card">
            <h3>2. Código Binario del Pavimento</h3>
            <p><strong>Amarillo</strong> separa tráfico en sentidos opuestos; <strong>Blanco</strong> separa carriles en la misma dirección. Discontinua = permitido rebasar/cambiar; Sólida = no cruzar.</p>
          </article>
          <article class="card">
            <h3>3. Derecho de Paso y Rotondas</h3>
            <p>Policía/banderero &gt; Emergencias con luces y peatones en cruces &gt; Quien ya está dentro de intersección o rotonda &gt; En 4 altos: primero en llegar o vehículo a la derecha.</p>
          </article>
          <article class="card">
            <h3>4. Guía Completa y Metodología (Ref. Utah)</h3>
            <p>Nuestra <a href="../utah/#metodologia">Guía Maestra de Traducción (EN ↔ ES), 6 Patrones y 4 Fases de Estudio</a> ya está lista y te sirve para dominar la terminología legal de AAMVA.</p>
          </article>
        </div>
      </div>
    </section>

    <section style="border-bottom: none;">
      <div class="container">
        <h2>Proyecto Comunitario de Ramon Rios Jr. (RamonRios.net)</h2>
        <p class="lead" style="margin-bottom: 14px;">
          ¿Quieres apoyar este proyecto gratuito, leer artículos sobre tecnología e inteligencia artificial o recibir aviso cuando publiquemos el manual completo de <strong>{html.escape(name_es)}</strong>?
        </p>
        <div class="cta-row" style="margin: 0;">
          <a class="btn btn-primary" href="https://ramonrios.net/contactus" target="_blank" rel="noopener">Suscribirme en RamonRios.net</a>
          <a class="btn btn-secondary" href="https://ramonrios.net/blog" target="_blank" rel="noopener">Explorar Blogs</a>
          <a class="btn btn-secondary" href="../">← Volver al Mapa Nacional</a>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="container footer-grid">
      <div><strong>Ramon Rios Jr.</strong> · <a href="https://ramonrios.net" target="_blank" rel="noopener">RamonRios.net</a> · <a href="mailto:info@ramonrios.net">info@ramonrios.net</a></div>
      <div>Recurso educativo no oficial · <a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a> · <a href="../">Mapa EE. UU. y PR</a></div>
    </div>
  </footer>
</body>
</html>
"""
        with open(os.path.join(sub_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(sub_html)
        count += 1
    print(f"Wrote {count} jurisdiction subpages in {DOCS_DIR}")


def build_sitemap():
    urls = [
        f"{BASE_URL}/",
        f"{BASE_URL}/utah/",
        f"{BASE_URL}/ohio/",
        f"{BASE_URL}/puerto-rico/",
    ]
    items = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-10</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{'1.0' if u == BASE_URL + '/' else '0.9'}</priority>\n  </url>"
        for u in urls
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n'
    with open(os.path.join(DOCS_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print("Updated sitemap.xml")


if __name__ == "__main__":
    assert len(JURISDICTIONS) == 56, f"Expected 56 jurisdictions, got {len(JURISDICTIONS)}"
    build_national_map_html()
    build_subpages()
    build_sitemap()
