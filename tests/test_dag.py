from pathlib import Path
import py_compile


def test_airflow_dag_file_is_valid_python() -> None:
    project_root = Path(__file__).resolve().parents[1]
    dag_path = project_root / "dags" / "coincap_pipeline.py"

    py_compile.compile(str(dag_path), doraise=True)
