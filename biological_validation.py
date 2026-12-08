"""Cadre de validation biologique du moteur de formulation.
Ne confond pas validation mathématique et validation NASEM complète.
"""
from dataclasses import dataclass, asdict
import json
from pathlib import Path

@dataclass
class Benchmark:
    name: str
    animal_type: str
    expected: dict
    tolerance: dict
    source: str

# Benchmark de cohérence provenant du rapport utilisateur fourni au projet.
# Ce n'est pas présenté comme un cas officiel NASEM.
FIELD_BENCHMARK = Benchmark(
    name="RTM 1GR Mathilde, 1 novembre 2026",
    animal_type="Vaches en lait",
    expected={"dm_kg":22.96,"nel_mcal_kg_dm":1.5618,"cp_pct_dm":15.575,"ndf_pct_dm":33.1651,"starch_pct_dm":23.5,"fat_pct_dm":3.6207},
    tolerance={"dm_kg":0.02,"nel_mcal_kg_dm":0.002,"cp_pct_dm":0.02,"ndf_pct_dm":0.03,"starch_pct_dm":0.02,"fat_pct_dm":0.02},
    source="RTM 1GR MATHILDE 1 NOVEMBRE 2026 (1).pdf"
)

def compare(observed, benchmark=FIELD_BENCHMARK):
    checks={}
    for key, exp in benchmark.expected.items():
        obs=observed.get(key)
        tol=benchmark.tolerance[key]
        checks[key]={"expected":exp,"observed":obs,"tolerance":tol,"pass":obs is not None and abs(obs-exp)<=tol}
    return {"benchmark":asdict(benchmark),"checks":checks,"pass":all(x["pass"] for x in checks.values())}

def readiness_audit():
    # Fonctions nécessaires avant de prétendre à une validation biologique NASEM 2021.
    items={
      "animal_inputs_and_group_types": True,
      "exact_linear_solver": True,
      "feed_analysis_import": True,
      "nasem_dmi_equations": True,
      "nasem_diet_level_de_me_nel": True,
      "nasem_metabolizable_protein_and_amino_acids": True,
      "nasem_mineral_absorption_and_requirements": False,
      "nasem_vitamin_requirements": False,
      "nasem_dry_transition_cow_model": True,
      "comparison_to_recognized_nasem_python_demo": True
    }
    return {"items":items,"biologically_validated":all(items.values())}

if __name__=='__main__':
    out={"readiness":readiness_audit(),"field_benchmark":asdict(FIELD_BENCHMARK),"conclusion":"VALIDÉ" if readiness_audit()["biologically_validated"] else "NON VALIDÉ BIOLOGIQUEMENT"}
    Path(__file__).with_name('BIOLOGICAL_VALIDATION_STATUS.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
