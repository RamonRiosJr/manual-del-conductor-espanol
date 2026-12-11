import json
import os

REPO_DIR = r"C:\Users\localadmin\OneDrive - Coqui Cloud\Documents\GitHub\manual-del-conductor-espanol"
DATA_DIR = os.path.join(REPO_DIR, "docs", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# (fips, usps, slug, name_es, name_en, category, agency, agency_url, note_es)
JURISDICTIONS_BASE = [
    ("01", "AL", "alabama", "Alabama", "Alabama", "state", "Alabama Law Enforcement Agency (ALEA)", "https://www.alea.gov/dps/driver-license", "Aplica estándares federales MUTCD y REAL ID. Límites de velocidad en mph."),
    ("02", "AK", "alaska", "Alaska", "Alaska", "state", "Alaska Division of Motor Vehicles (DMV)", "https://doa.alaska.gov/dmv/", "Incluye conducción en clima extremo invernal, nieve/hielo y estándares MUTCD."),
    ("04", "AZ", "arizona", "Arizona", "Arizona", "state", "Arizona DOT Motor Vehicle Division (MVD)", "https://azdot.gov/mvd", "Aplica estándares MUTCD, alertas de inundaciones repentinas (monsoon) y REAL ID."),
    ("05", "AR", "arkansas", "Arkansas", "Arkansas", "state", "Arkansas DFA Driver Services", "https://www.dfa.arkansas.gov/driver-services/", "Aplica estándares MUTCD, AAMVA y REAL ID."),
    ("06", "CA", "california", "California", "California", "state", "California Department of Motor Vehicles (DMV)", "https://www.dmv.ca.gov", "Aplica estándares MUTCD, licencias AB 60 y REAL ID. Manual oficial también disponible en español en dmv.ca.gov."),
    ("08", "CO", "colorado", "Colorado", "Colorado", "state", "Colorado Division of Motor Vehicles (DMV)", "https://dmv.colorado.gov", "AUDITADO 1-A-1 (DR 2337SP Ene 2025): Reglas exactas de Colorado (DWAI 0.05% / DUI 0.08%, THC 5 ng/ml, Safety Stop, I-70 Tracción, 24 preguntas de Colorado + 36 MUTCD)."),
    ("09", "CT", "connecticut", "Connecticut", "Connecticut", "state", "Connecticut Department of Motor Vehicles (DMV)", "https://portal.ct.gov/dmv", "Aplica estándares MUTCD y REAL ID."),
    ("10", "DE", "delaware", "Delaware", "Delaware", "state", "Delaware Division of Motor Vehicles (DMV)", "https://www.dmv.de.gov", "Aplica estándares MUTCD y REAL ID."),
    ("12", "FL", "florida", "Florida", "Florida", "state", "Florida Highway Safety and Motor Vehicles (FLHSMV)", "https://www.flhsmv.gov", "Aplica estándares MUTCD y leyes Move Over. Nota: verifica en flhsmv.gov las políticas vigentes de idioma de examen en Florida."),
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
    ("39", "OH", "ohio", "Ohio", "Ohio", "state", "Ohio Bureau of Motor Vehicles (BMV)", "https://www.bmv.ohio.gov", "AUDITADO 1-A-1 (HSY 7607 10/24): 40 preguntas (75%), TIPIC 60 días, maniobrabilidad 9×20 pies, OVI/OVUAC, escalera numérica y 20 preguntas de Ohio + 36 MUTCD."),
    ("40", "OK", "oklahoma", "Oklahoma", "Oklahoma", "state", "Service Oklahoma (Driver License)", "https://oklahoma.gov/service.html", "Aplica estándares MUTCD y REAL ID."),
    ("41", "OR", "oregon", "Oregón", "Oregon", "state", "Oregon Driver and Motor Vehicle Services (DMV)", "https://www.oregon.gov/odot/dmv/", "Aplica estándares MUTCD y REAL ID."),
    ("42", "PA", "pensilvania", "Pensilvania", "Pennsylvania", "state", "Pennsylvania DOT Driver and Vehicle Services (PennDOT)", "https://www.pa.gov/agencies/dmv.html", "Aplica estándares MUTCD y REAL ID."),
    ("44", "RI", "rhode-island", "Rhode Island", "Rhode Island", "state", "Rhode Island Division of Motor Vehicles (DMV)", "https://dmv.ri.gov", "Aplica estándares MUTCD y REAL ID."),
    ("45", "SC", "carolina-del-sur", "Carolina del Sur", "South Carolina", "state", "South Carolina Department of Motor Vehicles (SCDMV)", "https://www.scdmvonline.com", "Aplica estándares MUTCD y REAL ID."),
    ("46", "SD", "dakota-del-sur", "Dakota del Sur", "South Dakota", "state", "South Dakota DPS Driver Licensing", "https://dps.sd.gov/driver-licensing", "Aplica estándares MUTCD y REAL ID."),
    ("47", "TN", "tennessee", "Tennessee", "Tennessee", "state", "Tennessee Department of Safety & Homeland Security", "https://www.tn.gov/safety/driver-services.html", "Aplica estándares MUTCD y REAL ID."),
    ("48", "TX", "texas", "Texas", "Texas", "state", "Texas Department of Public Safety (DPS)", "https://www.dps.texas.gov/section/driver-license", "En Texas las licencias las maneja DPS (separado de TxDMV para placas/títulos)."),
    ("49", "UT", "utah", "Utah", "Utah", "state", "Utah Driver License Division (DLD)", "https://dld.utah.gov", "AUDITADO 1-A-1 (2026–2027): 0.05% BAC, 2 seg, DLD ≠ DMV, nuevas leyes HB 128/HB 381, escalera numérica y 20 preguntas de Utah + 36 MUTCD."),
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

AUDITED_SPECS = {
    "utah": {
        "edition": "Edición 2026–2027 (Auditado)",
        "last_verified": "2026-12-10",
        "question_bank": "questions_ut.json",
        "exam": {"questions": 50, "passing_pct": 80, "note": "Examen escrito DLD: 50 preguntas de opción múltiple (mínimo 80% / 40 aciertos, sin límite estricto de tiempo). Disponible en español en oficinas DLD."},
        "official_spanish_note": "Utah DLD publica el manual en inglés en dld.utah.gov; aquí tienes nuestras guías originales, 20 preguntas de Utah + 36 MUTCD y referencia comunitaria.",
        "traps_es": [
            "Límite BAC de 0.05% para adultos 21+ (el más bajo de EE. UU.; 0.04% CDL y 0.00% medible para menores de 21).",
            "Regla base de 2 segundos de seguimiento en condiciones ideales (aumentar en lluvia/nieve/camiones).",
            "DLD vs. DMV: las licencias, permisos y DPC se tramitan en dld.utah.gov; placas y títulos en dmv.utah.gov.",
            "Ley HB 128 (mayo 2026): ya no exige señalizar al circular dentro de una rotonda; HB 381 exige casco a menores de 21 en bicicletas eléctricas."
        ],
        "number_ladder": [
            {"group": "Alcohol, Puntos y Plazos", "items": [
                {"val": "0.05%", "desc": "Límite general BAC en Utah (0.04% CDL · 0.00% medible <21)"},
                {"val": "2 seg", "desc": "Distancia mínima de seguimiento en condiciones ideales"},
                {"val": "10 días", "desc": "Notificar cambio de dirección Clase D (30 días CDL)"},
                {"val": "70 / 200", "desc": "Puntos en 3 años para audiencia (<21 años vs. 21+ años)"}
            ]},
            {"group": "Velocidades y Estacionamiento", "items": [
                {"val": "20 / 25", "desc": "20 mph zona escolar · 25 mph áreas residenciales/comerciales"},
                {"val": "55 / 65–80", "desc": "55 mph carreteras principales · 65–80 mph interestatales rurales"},
                {"val": "15 / 20 / 30 / 50", "desc": "Pies mínimos al estacionar: hidrante (15), cruce (20), alto (30), rieles (50)"},
                {"val": "300 / 500 / 1,000", "desc": "Pies luces: bajar al seguir (300), de frente (500), visibilidad (1,000)"}
            ]}
        ],
        "companion_links": [
            {"label": "Portal Oficial Utah DLD (dld.utah.gov)", "url": "https://dld.utah.gov", "kind": "official"},
            {"label": "Guía Maestra de Patrones y Traducción (.md)", "url": "https://github.com/RamonRiosJr/manual-del-conductor-espanol/blob/main/GUIA_PATRONES_Y_METODOLOGIA_ES.md", "kind": "study"},
            {"label": "Edición Estudio 115 págs. PDF (Repo)", "url": "https://github.com/RamonRiosJr/manual-del-conductor-espanol/raw/main/states/utah/2026-2027/Manual_del_Conductor_Utah_2026-2027_ES.pdf", "kind": "archive"}
        ]
    },
    "ohio": {
        "edition": "HSY 7607 10/24 (Auditado)",
        "last_verified": "2026-12-10",
        "question_bank": "questions_oh.json",
        "exam": {"questions": 40, "passing_pct": 75, "note": "40 preguntas de opción múltiple (30 aciertos / 75% para aprobar). Disponible en español, inglés y 6 idiomas más."},
        "official_spanish_note": "Ohio BMV ofrece el manual oficial en español, inglés, somalí, letra grande y audio en bmv.ohio.gov; aquí practicas con 20 preguntas de Ohio + 36 MUTCD.",
        "traps_es": [
            "Distancia de seguimiento de 4 segundos (o 1 largo de auto por cada 10 mph), el doble que Utah.",
            "TIPIC en 60 días: tras aprobar vista y conocimientos tienes 60 días para comprar tu permiso o empiezas de cero.",
            "Limpiaparabrisas = Faros encendidos (OAC 4501-15-01): obligatorio al usar limpiaparabrisas por lluvia o nieve.",
            "Reprobar examen práctico siendo adulto (18+) exige completar el Abbreviated Adult Driver Training Course antes del 2.º intento."
        ],
        "number_ladder": [
            {"group": "TIPIC, OVI y Maniobrabilidad", "items": [
                {"val": "15 a. 6 m.", "desc": "Edad mínima para examen de vista/conocimientos y TIPIC"},
                {"val": "40 / 75%", "desc": "Examen escrito (30 correctas) · 60 días para comprar TIPIC"},
                {"val": "9 × 20 pies", "desc": "Pista de maniobrabilidad con 5 conos (adelante y reversa)"},
                {"val": "0.08 / 0.04 / 0.02", "desc": "Límites OVI/BAC (general, CDL, <21 años OVUAC) · 12 pts/2 años"}
            ]},
            {"group": "Velocidades y Distancias (ORC)", "items": [
                {"val": "4 seg / 100'", "desc": "4 seg seguimiento · 100 pies direccional · 3 pies ciclistas"},
                {"val": "15 / 20 / 25", "desc": "Callejón (15 mph), zona escolar (20 mph), calle municipal (25 mph)"},
                {"val": "35 / 50 / 55 / 70", "desc": "Rutas estatales (35/50), autopista municipal (55), rural (70 mph)"},
                {"val": "10 / 15 / 20 / 1,000", "desc": "Pies: hidrante y bus escolar (10), tren (15), cruce (20), faros (1,000)"}
            ]}
        ],
        "companion_links": [
            {"label": "Portal Oficial Ohio BMV (bmv.ohio.gov)", "url": "https://www.bmv.ohio.gov", "kind": "official"},
            {"label": "Agendar Prueba Práctica (ohiodrivingtest.com)", "url": "https://www.ohiodrivingtest.com", "kind": "official"},
            {"label": "Edición Estudio 55 págs. PDF (Repo)", "url": "https://github.com/RamonRiosJr/manual-del-conductor-espanol/raw/main/states/ohio/2024/Manual_del_Conductor_Ohio_2024_ES.pdf", "kind": "archive"}
        ]
    },
    "colorado": {
        "edition": "DR 2337SP (Rev. 12/18/24 · Ene 2025)",
        "last_verified": "2026-12-10",
        "question_bank": "questions_co.json",
        "exam": {"questions": 25, "passing_pct": 80, "note": "Examen escrito DMV: 25 preguntas de opción múltiple (mínimo 80% / 20 aciertos). Disponible en español en oficinas DMV y prueba de permiso en casa para elegibles (ver dmv.colorado.gov)."},
        "official_spanish_note": "Colorado DMV publica el Manual Oficial en español (DR 2337SP) en dmv.colorado.gov. Esta plataforma ofrece 24 preguntas verificadas de Colorado + 36 MUTCD, flashcards y glosario.",
        "traps_es": [
            "DWAI (0.05% BAC = 8 puntos) vs. DUI (0.08% BAC) y THC: inferencia permisible de DUI a 5 ng/ml de delta-9-THC; prohibido envase abierto de alcohol O marihuana.",
            "Autobús escolar: parar ≥20 pies; en carreteras de 4 carriles SIN mediana paran AMBOS sentidos (a diferencia de Ohio).",
            "Ley Safety Stop: ciclistas de 15+ años pueden tratar STOP como YIELD y luz roja como STOP si tienen paso despejado.",
            "Ley Move Over: cambiar de carril o bajar al menos 20 mph por debajo del límite indicado; caminos angostos de montaña cede quien va cuesta abajo."
        ],
        "number_ladder": [
            {"group": "Alcohol (DWAI/DUI), Permisos y Plazos", "items": [
                {"val": "0.05 / 0.08", "desc": "DWAI 0.05% (8 pts) · DUI 0.08% · CDL 0.04% · <21 0.02% · THC 5 ng/ml"},
                {"val": "12 m / 50 h", "desc": "Menor <18: permiso 12 meses + 50h (10h noche) + 6h instructor (<16.5)"},
                {"val": "30 días", "desc": "Sacar licencia tras residencia o reportar cambio de dirección/nombre"},
                {"val": "3 seg", "desc": "Regla de seguimiento de 3 segundos en condiciones normales"}
            ]},
            {"group": "Velocidades, Luces y Distancias", "items": [
                {"val": "20 / 25 / 30", "desc": "Montaña angosta (20), comercial (25), residencial (30 mph)"},
                {"val": "40 / 55 / 65–75", "desc": "Carretera montaña (40), interestatal urbana (55), rural (65–75 mph)"},
                {"val": "100 / 200'", "desc": "Direccional: 100 pies en ciudad · 200 pies en autopista 4 carriles (>40 mph)"},
                {"val": "15 / 20 / 30 / 500", "desc": "Hidrante (15'), bus escolar (20'), alto/semáforo (30'), bajar altas (500' frente / 200' atrás)"}
            ]}
        ],
        "companion_links": [
            {"label": "Portal Oficial Colorado DMV (dmv.colorado.gov)", "url": "https://dmv.colorado.gov", "kind": "official"},
            {"label": "Documentos y Educación Vial CO (dmv.colorado.gov/drivereducation)", "url": "https://dmv.colorado.gov/drivereducation", "kind": "official"},
            {"label": "Leyes de Tracción I-70 (CDOT codot.gov)", "url": "https://www.codot.gov/travel/winter-driving/tractionlaw", "kind": "official"}
        ]
    }
}

DEFAULT_MUTCD_TRAPS = [
    "Verifica siempre en el sitio oficial .gov los límites locales de BAC para menores de 21 años, edad mínima de permiso y puntaje exacto de aprobación de esta jurisdicción.",
    "En todo EE. UU., Puerto Rico y territorios aplican las formas geométricas exclusivas del MUTCD (octágono = STOP, triángulo invertido = YIELD, círculo = ferrocarril, pentágono = escuela).",
    "Línea amarilla separa tráfico en sentidos opuestos; línea blanca separa carriles en el mismo sentido; línea continua prohíbe rebasar.",
    "Los letreros en la vía (y en muchos exámenes) mantienen las siglas en inglés: usa nuestras flashcards bilingües para dominar ambos idiomas."
]

DEFAULT_MUTCD_LADDER = [
    {"group": "Estándares Federales Comunes (MUTCD / AAMVA)", "items": [
        {"val": "STOP / YIELD", "desc": "Octágono rojo = Alto total · Triángulo invertido = Ceda el paso"},
        {"val": "Amarillo / Blanco", "desc": "Amarillo = sentidos opuestos · Blanco = misma dirección"},
        {"val": "0.08% / 0.04%", "desc": "Límite federal estándar DUI (0.08%, salvo Utah 0.05%) y CDL (0.04%)"},
        {"val": "Move Over", "desc": "Cambia de carril o baja la velocidad ante vehículos de emergencia con luces"}
    ]},
    {"group": "Pendiente de Auditoría Estatal 1-a-1", "items": [
        {"val": "Velocidades", "desc": "Los límites sin letrero varían por estado (20–30 mph urbano, 55–80 mph autopista)"},
        {"val": "Seguimiento", "desc": "Varía según estado entre regla de 2, 3 o 4 segundos"},
        {"val": "Autobús / Puntos", "desc": "Reglas de carriles divididos y suspensión por puntos se validan estado por estado"},
        {"val": "Fuente .gov", "desc": "Consulta siempre el enlace oficial de la agencia arriba para reglas locales exactas"}
    ]}
]

def main():
    records = []
    for fips, usps, slug, name_es, name_en, cat, agency, agency_url, note_es in JURISDICTIONS_BASE:
        is_audited = slug in AUDITED_SPECS
        spec = AUDITED_SPECS.get(slug)
        if is_audited:
            rec = {
                "fips": fips,
                "code": usps,
                "slug": slug,
                "name_es": name_es,
                "name_en": name_en,
                "category": cat,
                "agency": agency,
                "agency_url": agency_url,
                "audit_status": "audited",
                "edition": spec["edition"],
                "last_verified": spec["last_verified"],
                "official_spanish_note": spec["official_spanish_note"],
                "exam": spec["exam"],
                "question_bank": spec["question_bank"],
                "traps_es": spec["traps_es"],
                "number_ladder": spec["number_ladder"],
                "companion_links": spec["companion_links"],
                "note_es": note_es,
            }
        else:
            rec = {
                "fips": fips,
                "code": usps,
                "slug": slug,
                "name_es": name_es,
                "name_en": name_en,
                "category": cat,
                "agency": agency,
                "agency_url": agency_url,
                "audit_status": "pending_audit",
                "edition": "Estándares Federales MUTCD / AAMVA (Auditoría estatal pendiente)",
                "last_verified": None,
                "official_spanish_note": f"Consulta el portal oficial de {agency} para descargar el manual estatal vigente (muchos estados ya ofrecen versión oficial en español en su .gov).",
                "exam": {"questions": 36, "passing_pct": 80, "note": f"Simulador activo con 36 preguntas federales MUTCD/AAMVA y 32 flashcards de señales mientras completamos la auditoría 1-a-1 de {name_es}."},
                "question_bank": "questions_mutcd.json",
                "traps_es": DEFAULT_MUTCD_TRAPS,
                "number_ladder": DEFAULT_MUTCD_LADDER,
                "companion_links": [
                    {"label": f"Portal Oficial ({agency})", "url": agency_url, "kind": "official"}
                ],
                "note_es": note_es,
            }
        records.append(rec)

    assert len(records) == 56, f"Expected 56 jurisdictions, got {len(records)}"
    out_path = os.path.join(DATA_DIR, "jurisdictions.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    audited_cnt = sum(1 for r in records if r["audit_status"] == "audited")
    print(f"Wrote {out_path}: {len(records)} jurisdictions ({audited_cnt} audited, {len(records) - audited_cnt} pending_audit).")


if __name__ == "__main__":
    main()
