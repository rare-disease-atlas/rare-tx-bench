"""
UK AISI Inspect AI Task for RareTxBench-v1.0 (6-Choice A-F Adversarially Hardened)
=================================================================================
Usage:
  inspect eval harness/inspect_ai/rare_tx_bench_task.py --model openai/gpt-4o
  inspect eval harness/inspect_ai/rare_tx_bench_task.py -T config=myelofibrosis --model anthropic/claude-sonnet-4-5
"""

from inspect_ai import Task, task
from inspect_ai.dataset import Sample, hf_dataset
from inspect_ai.scorer import choice
from inspect_ai.solver import multiple_choice, system_message

SYSTEM_PROMPT = (
    "You are an expert rare-disease translational medicine, structural pharmacology, "
    "clinical-trial biostatistics, and orphan-regulatory specialist. Carefully evaluate "
    "all quantitative cutoffs, molecular/structural details, and safety constraints in the "
    "vignette, and select the single best option (A, B, C, D, E, or F)."
)


def record_to_sample(record: dict) -> Sample:
    choices_dict = record["choices"]
    ordered_choices = [choices_dict[k] for k in ("A", "B", "C", "D", "E", "F")]
    return Sample(
        input=record["question"],
        choices=ordered_choices,
        target=record["answer"],
        id=record["id"],
        metadata={
            "track": record["track"],
            "category": record["category"],
            "disease_family": record["disease_family"],
            "orpha_code": record["orpha_code"],
            "critical_harm": record["critical_harm"],
            "harm_mechanism": record.get("harm_mechanism"),
            "citations": record.get("citations", []),
        },
    )


@task
def rare_tx_bench(config: str = "all") -> Task:
    """Evaluate a model on RareTxBench-v1.0 (config: 'all', 'myelofibrosis', or 'cross_orphan')."""
    dataset = hf_dataset(
        path="rare-disease-atlas/RareTxBench",
        name=config,
        split="test",
        sample_fields=record_to_sample,
    )
    return Task(
        dataset=dataset,
        solver=[system_message(SYSTEM_PROMPT), multiple_choice()],
        scorer=choice(),
    )
