import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ahp import solve_ahp_pairwise_matrix, validate_saaty_matrix


def main():
    gates_path = ROOT / "configs" / "quality_gates.yaml"
    cfg_path = ROOT / "configs" / "framework_config.yaml"
    summary_path = ROOT / "outputs" / "evaluation_summary.json"
    readme_path = ROOT / "README.md"
    report_path = ROOT / "report" / "evaluation_report.md"

    with open(gates_path, "r", encoding="utf-8") as f:
        gates = yaml.safe_load(f)
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    errors = []

    if not summary_path.exists():
        errors.append("[G1] Thiếu outputs/evaluation_summary.json. Hãy chạy scripts/evaluate_all.py trước.")
    else:
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        leak = summary.get("leakage_audit_he_admin_demo", {})
        if not leak.get("leakage_detected", False):
            errors.append(
                f"[G1] leakage_audit_he_admin_demo không phát hiện rò rỉ trên tập Synthetic Demo (corr={leak.get('corr_with_row_mean')})."
            )

    required_cards = [
        ROOT / "docs" / "DATA_CARDS" / "VN_OSF_d2v5r_AI_Acceptance_HE_Vietnam_GenZ_edu789.md",
        ROOT / "docs" / "DATA_CARDS" / "VN_OSF_c42s3_VN_Students_Digital_Creativity_data.md",
        ROOT / "docs" / "DATA_CARDS" / "SYNTHETIC_DEMO.md",
    ]
    for card in required_cards:
        if not card.exists():
            errors.append(f"[G2] Thiếu Data Card bắt buộc: {card.relative_to(ROOT)}")

    banned_tokens = [
        "94.33%",
        "94,33%",
        "92.4%",
        "92,4%",
        "55.000+",
        "88.000+",
        "CR = 0.0012",
        "CR=0.0012",
        "0,0012",
        "Manuscript-R1",
        "Manuscript - R1",
        "/home/conganh",
    ]
    for doc in [readme_path, report_path]:
        if doc.exists():
            txt = doc.read_text(encoding="utf-8")
            for tok in banned_tokens:
                if tok in txt:
                    errors.append(f"[G3] Phát hiện số liệu cấm '{tok}' trong {doc.relative_to(ROOT)}")

    mat = cfg["ahp"]["pairwise_matrix"]
    chk = validate_saaty_matrix(mat)
    if not chk["valid"]:
        errors.append(f"[G4] Ma trận AHP vi phạm thang Saaty 1-9: {chk['reason']}")
    ahp_res = solve_ahp_pairwise_matrix(cfg["ahp"]["criteria"], mat, cr_threshold=gates["ahp"]["cr_max"])
    if not ahp_res["is_consistent"]:
        errors.append(f"[G4] CR của ma trận AHP ({ahp_res['consistency_ratio_CR']}) >= {gates['ahp']['cr_max']}")

    role_cfg_path = ROOT / "configs" / "job_role_profiles.yaml"
    legal_doc = ROOT / "docs" / "LEGAL_AI_GOVERNANCE.md"
    if not role_cfg_path.exists():
        errors.append("[G5] Thiếu configs/job_role_profiles.yaml")
    else:
        role_cfg = yaml.safe_load(role_cfg_path.read_text(encoding="utf-8"))
        for rname, rdata in role_cfg.get("roles", {}).items():
            wsum = sum(rdata.get("ahp_weights", {}).values())
            if abs(wsum - 1.0) > 1e-4:
                errors.append(f"[G5] Tổng trọng số AHP của vị trí '{rname}' = {wsum} != 1.0")
    if not legal_doc.exists():
        errors.append(f"[G5] Thiếu tài liệu pháp lý bắt buộc: {legal_doc.relative_to(ROOT)}")

    print("=" * 72)
    print("KIỂM TRA CỔNG CHẤT LƯỢNG (QUALITY GATES G1-G5)")
    print("=" * 72)
    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        sys.exit(1)

    print("[PASS] G1: Kiểm toán rò rỉ nhãn hoạt động đúng trên Synthetic Demo.")
    print("[PASS] G2: Đủ Data Cards cho dữ liệu thật và dữ liệu mô phỏng.")
    print("[PASS] G3: README & evaluation_report.md sạch số liệu thổi phồng.")
    print("[PASS] G4: Ma trận AHP chuẩn Saaty 1-9, CR = " + str(ahp_res['consistency_ratio_CR']) + f" < {gates['ahp']['cr_max']}.")
    print("[PASS] G5: Hồ sơ vị trí việc làm (5 phòng ban) & tài liệu pháp lý AI v3 hợp lệ.")


if __name__ == "__main__":
    main()
