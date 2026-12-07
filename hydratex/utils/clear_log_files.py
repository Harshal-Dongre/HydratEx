import shutil
from pathlib import Path

import typer

parent_dir = Path(__file__).resolve().parent.parent
output_dir = parent_dir / 'outputs'


def clear_log_files(
        folder: str,
) -> None:

    if folder == "logs":
        target_dir = Path(output_dir / "logs")

        if target_dir.is_dir():
            for file in target_dir.rglob("*.log"):
                if file.is_file():
                    file.unlink()

            typer.echo("LOG files cleared from 'Outputs' directory.")

    elif folder == "json":
        target_dir = Path(output_dir / "json")

        if target_dir.is_dir():
            for file in target_dir.rglob("*.json"):
                if file.is_file():
                    file.unlink()

            typer.echo("JSON files cleared from 'Outputs' directory.")

    elif folder == "csv":
        target_dir = Path(output_dir / "csv")
        if target_dir.is_dir():
            for file in target_dir.rglob("*.csv"):
                if file.is_file():
                    file.unlink()

            typer.echo("CSV files cleared from 'Outputs' directory.")

    elif folder == "all":
        base_dir = Path(output_dir)
        if base_dir.is_dir():
            for entry in base_dir.iterdir():
                if entry.is_symlink() or entry.is_file():
                    entry.unlink()
                elif entry.is_dir():
                    shutil.rmtree(entry)

            typer.echo(f"All files and folders cleared from 'Outputs' directory.")


    else:
        typer.echo("Invalid 'folder': choose among 'logs', 'json' or 'csv'.")




