"""Intégration du modèle NASEM 2021 porté en Python.
Les équations sont fournies par le paquet nasem_dairy, dérivé du code R officiel.
"""
from dataclasses import dataclass

REFERENCE_LACTATING_OUTPUT = {
    "Mlk_Prod_comp": 34.197,
    "MlkFat_Milk": 0.053,
    "MlkNP_Milk": 0.037,
    "Mlk_Prod_MPalow": 35.906,
    "Mlk_Prod_NEalow": 31.261,
    "An_MEIn": 59.976,
    "Trg_MEuse": 52.195,
    "An_MPIn_g": 2565.214,
    "An_MPuse_g_Trg": 1989.985,
    "An_RDPIn_g": 3556.058,
    "An_DCADmeq": 96.453,
    "Du_MiCP": 2.0524052134583415,
}
REFERENCE_SOURCE = "nasem_dairy 1.0.2 PyPI, lactating_cow_test output snapshot"


def _nd():
    try:
        import nasem_dairy as nd
        return nd
    except ImportError as exc:
        raise RuntimeError("Le paquet nasem_dairy n'est pas installé. Exécuter demarrer.bat ou: pip install nasem_dairy==1.0.2") from exc


def run_demo(name="lactating_cow_test"):
    nd = _nd()
    user_diet, animal_input, equation_selection, infusion_input = nd.demo(name)
    output = nd.nasem(
        user_diet=user_diet,
        animal_input=animal_input,
        equation_selection=equation_selection,
        infusion_input=infusion_input,
    )
    return output


def get_values(output, keys):
    values = {}
    for key in keys:
        value = output.get_value(key)
        try: value = float(value)
        except (TypeError, ValueError): pass
        values[key] = value
    return values


def validate_lactating_demo(abs_tol=0.005, rel_tol=0.0005):
    out = run_demo("lactating_cow_test")
    observed = get_values(out, REFERENCE_LACTATING_OUTPUT)
    checks = {}
    for key, expected in REFERENCE_LACTATING_OUTPUT.items():
        obs = observed[key]
        tol = max(abs_tol, abs(expected) * rel_tol)
        checks[key] = {
            "expected": expected,
            "observed": obs,
            "tolerance": tol,
            "pass": isinstance(obs, (int, float)) and abs(obs - expected) <= tol,
        }
    return {
        "case": "lactating_cow_test",
        "source": REFERENCE_SOURCE,
        "checks": checks,
        "pass": all(x["pass"] for x in checks.values()),
        "report_table1_1": out.get_report("table1_1").to_dict(orient="records"),
    }


def run_custom(user_diet, animal_input, equation_selection, infusion_input=None):
    nd = _nd()
    import pandas as pd
    diet = pd.DataFrame(user_diet)
    output = nd.nasem(
        user_diet=diet,
        animal_input=animal_input,
        equation_selection=equation_selection,
        infusion_input=infusion_input,
    )
    keys = list(REFERENCE_LACTATING_OUTPUT)
    return {"snapshot": get_values(output, keys)}

def _set_first(d, aliases, value):
    for key in aliases:
        if key in d:
            d[key] = value
            return key
    return None


def evaluate_app_state(state):
    """Évalue la ration courante avec le moteur NASEM quand tous les aliments sont mappés."""
    nd = _nd()
    import pandas as pd
    demo_diet, animal, equations, infusion = nd.demo("lactating_cow_test")
    rows = []
    for row in state.get("ration", []):
        food = state["ingredients"][row["i"]]
        feed_name = food.get("nasemName")
        if not feed_name:
            raise ValueError(f"Associer l'ingrédient '{food.get('name')}' à un aliment de la bibliothèque NASEM.")
        dm = float(food.get("dm") or 0) / 100
        rows.append({"Fd_Name": feed_name, "kg_user": float(row.get("kg", 0)) * dm})
    for row in state.get("topdress", []):
        food = state["ingredients"][row["i"]]
        feed_name = food.get("nasemName")
        if not feed_name:
            raise ValueError(f"Associer l'aliment robot '{food.get('name')}' à un aliment de la bibliothèque NASEM.")
        dm = float(food.get("dm") or 0) / 100
        rows.append({"Fd_Name": feed_name, "kg_user": float(row.get("kg", 0)) * dm})
    if not rows:
        raise ValueError("La ration est vide.")
    group = state.get("group", {})
    applied = {}
    mapping = [
        (["An_BW", "An_BW_mature"], group.get("weight")),
        (["An_LactDay"], group.get("dim")),
        (["An_GestDay"], group.get("gestation")),
        (["Trg_MilkProd", "Mlk_Prod_comp"], group.get("milk")),
        (["Trg_MilkFatp", "MlkFat_Milk"], (group.get("fat") or 0) / 100),
        (["Trg_MilkNPp", "MlkNP_Milk"], (group.get("protein") or 0) / 100),
    ]
    for aliases, value in mapping:
        if value is not None:
            key = _set_first(animal, aliases, value)
            if key: applied[key] = value
    diet = pd.DataFrame(rows).groupby("Fd_Name", as_index=False)["kg_user"].sum()
    output = nd.nasem(diet, animal, equations, infusion_input=infusion)
    keys = list(REFERENCE_LACTATING_OUTPUT) + ["An_DMIn", "An_NDFIn", "An_StarchIn", "An_FAIn"]
    return {
        "diet": diet.to_dict(orient="records"),
        "animal_inputs_applied": applied,
        "snapshot": get_values(output, keys),
        "reports": {
            "animal": output.get_report("table1_1").to_dict(orient="records")
        },
    }
