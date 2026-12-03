"""Run the Python translations from the repository root and print main handoff counts."""
import runpy

workflow = {}
for module in ["dog_names", "baby_names", "dog_baby_matching", "income_areas", "final_analysis"]:
    workflow.update(runpy.run_path(f"translations/python/{module}.py", init_globals=workflow))
print("Prepared dogs:", len(workflow["dogs_prepared"]))
print("Matched dog/baby rows:", len(workflow["dogs_with_baby_name_measures"]))
print("Income comparison dogs:", len(workflow["dogs_for_income_comparison"]))
print(workflow["income_group_average_years"].to_string(index=False))
print("Name-years per $50,000:", workflow["income_year_change_per_50000"])
