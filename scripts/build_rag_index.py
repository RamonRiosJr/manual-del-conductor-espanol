import json
import os

REPO_DIR = r"C:\Users\localadmin\OneDrive - Coqui Cloud\Documents\GitHub\manual-del-conductor-espanol"
DATA_DIR = os.path.join(REPO_DIR, "docs", "data")


def load_json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def main():
    jurs = load_json("jurisdictions.json")
    signs = load_json("mutcd_signs.json")
    glossary = load_json("bilingual_glossary.json")

    chunks = []

    # 1. Compact state knowledge cards (1 per audited state summary + traps + ladder, and 1 stub per pending jurisdiction)
    for j in jurs:
        code = j["code"]
        if j["audit_status"] == "audited":
            chunks.append({
                "id": f"state-{code.lower()}-overview",
                "jurisdiction": code,
                "topic": "overview_exam_traps",
                "audit_status": "audited",
                "last_verified": j["last_verified"],
                "source_url": j["agency_url"],
                "content_es": (
                    f"{j['name_es']} ({code}) — Agencia: {j['agency']} ({j['agency_url']}). "
                    f"Edición: {j['edition']}. Examen: {j['exam']['note']} "
                    f"Trampas clave: " + " | ".join(j["traps_es"])
                ),
            })
            for idx, grp in enumerate(j["number_ladder"], start=1):
                items_txt = "; ".join(f"{it['val']}: {it['desc']}" for it in grp["items"])
                chunks.append({
                    "id": f"state-{code.lower()}-ladder-{idx}",
                    "jurisdiction": code,
                    "topic": grp["group"],
                    "audit_status": "audited",
                    "last_verified": j["last_verified"],
                    "source_url": j["agency_url"],
                    "content_es": f"{j['name_es']} ({code}) — {grp['group']}: {items_txt}",
                })
        else:
            chunks.append({
                "id": f"state-{code.lower()}-meta",
                "jurisdiction": code,
                "topic": "agency_mutcd_scope",
                "audit_status": "pending_audit",
                "last_verified": None,
                "source_url": j["agency_url"],
                "content_es": (
                    f"{j['name_es']} ({code}) — Agencia oficial: {j['agency']} ({j['agency_url']}). "
                    f"Nota: {j['note_es']} Estado de auditoría: pendiente de auditoría estatal 1-a-1; aplica base federal MUTCD."
                ),
            })

    # 2. Grouped compact MUTCD sign cards (low-token retrieval by category)
    by_cat = {}
    for s in signs:
        by_cat.setdefault(s["category"], []).append(s)
    for cat, items in by_cat.items():
        summary = " | ".join(
            f"{s['en_label']} ({s['code']}): {s['es_title']} — {s['es_meaning']} [{s['shape_rule']}]"
            for s in items
        )
        chunks.append({
            "id": f"mutcd-signs-{cat.lower().replace(' ', '-')}",
            "jurisdiction": "ALL",
            "topic": f"Señales MUTCD: {cat}",
            "audit_status": "audited",
            "last_verified": "2026-12-10",
            "source_url": "https://mutcd.fhwa.dot.gov",
            "content_es": summary,
        })

    # 3. Grouped bilingual glossary chunks (10 terms per chunk)
    for i in range(0, len(glossary), 10):
        batch = glossary[i:i + 10]
        txt = " | ".join(f"{g['en']} = {g['es']} ({g['scope']}): {g['tip']}" for g in batch)
        chunks.append({
            "id": f"glossary-batch-{i // 10 + 1}",
            "jurisdiction": "ALL",
            "topic": "Glosario Bilingüe EN-ES",
            "audit_status": "audited",
            "last_verified": "2026-12-10",
            "source_url": "https://ramonriosjr.github.io/manual-del-conductor-espanol/",
            "content_es": txt,
        })

    out_path = os.path.join(DATA_DIR, "rag_chunks.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)
    print(f"Wrote {out_path}: {len(chunks)} compact RAG chunks ready for low-token retrieval / SQLite ingestion.")


if __name__ == "__main__":
    main()
