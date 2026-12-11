import hashlib
import json
import os

REPO_DIR = r"C:\Users\localadmin\OneDrive - Coqui Cloud\Documents\GitHub\manual-del-conductor-espanol"
DATA_DIR = os.path.join(REPO_DIR, "docs", "data")
BASE_URL = "https://ramonriosjr.github.io/manual-del-conductor-espanol"


def load_json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def file_meta(name):
    path = os.path.join(DATA_DIR, name)
    raw = open(path, "rb").read()
    return {
        "file": name,
        "url": f"{BASE_URL}/data/{name}",
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def main():
    jurs = load_json("jurisdictions.json")
    signs = load_json("mutcd_signs.json")
    glossary = load_json("bilingual_glossary.json")
    q_mutcd = load_json("questions_mutcd.json")
    q_co = load_json("questions_co.json")
    q_oh = load_json("questions_oh.json")
    q_ut = load_json("questions_ut.json")

    chunks = []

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

    for i in range(0, len(glossary), 10):
        batch = glossary[i:i + 10]
        txt = " | ".join(f"{g['en']} = {g['es']} ({g['scope']}): {g['tip']}" for g in batch)
        chunks.append({
            "id": f"glossary-batch-{i // 10 + 1}",
            "jurisdiction": "ALL",
            "topic": "Glosario Bilingüe EN-ES",
            "audit_status": "audited",
            "last_verified": "2026-12-10",
            "source_url": f"{BASE_URL}/",
            "content_es": txt,
        })

    rag_path = os.path.join(DATA_DIR, "rag_chunks.json")
    with open(rag_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    audited_codes = sorted(j["code"] for j in jurs if j["audit_status"] == "audited")
    data_files = [
        "jurisdictions.json",
        "mutcd_signs.json",
        "bilingual_glossary.json",
        "questions_mutcd.json",
        "questions_co.json",
        "questions_oh.json",
        "questions_ut.json",
        "rag_chunks.json",
    ]
    manifest = {
        "schema_version": "2.0.0",
        "last_updated": "2026-12-10",
        "operator": "Coqui Cloud Dev Co.",
        "author": "Ramon Rios Jr. (https://ramonrios.net)",
        "contact": "info@ramonrios.net",
        "license": "CC-BY-NC-SA-4.0",
        "repository": "https://github.com/RamonRiosJr/manual-del-conductor-espanol",
        "site_url": f"{BASE_URL}/",
        "counts": {
            "jurisdictions": len(jurs),
            "audited_jurisdictions": len(audited_codes),
            "pending_audit_jurisdictions": len(jurs) - len(audited_codes),
            "mutcd_signs": len(signs),
            "bilingual_glossary": len(glossary),
            "questions_mutcd": len(q_mutcd),
            "questions_co": len(q_co),
            "questions_oh": len(q_oh),
            "questions_ut": len(q_ut),
            "questions_total": len(q_mutcd) + len(q_co) + len(q_oh) + len(q_ut),
            "rag_chunks": len(chunks),
        },
        "audited_codes": audited_codes,
        "files": [file_meta(name) for name in data_files],
    }
    manifest_path = os.path.join(DATA_DIR, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"Wrote {rag_path} ({len(chunks)} chunks) and {manifest_path} ({manifest['counts']['questions_total']} total questions).")


if __name__ == "__main__":
    main()
