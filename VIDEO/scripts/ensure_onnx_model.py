"""Export a VIDEO model when only a chip-specific runtime is deployed."""
import argparse
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    source, output = args.input, args.output
    if output.is_file() and not args.force and (
        not source.is_file() or output.stat().st_mtime >= source.stat().st_mtime
    ):
        return

    from ultralytics import YOLO

    output.parent.mkdir(parents=True, exist_ok=True)
    model = YOLO(str(source))
    exported = Path(model.export(format='onnx', imgsz=640, simplify=True, opset=12))
    if exported.resolve() != output.resolve():
        shutil.copyfile(exported, output)
    names = model.names
    labels = [names[i] for i in range(len(names))]
    output.with_suffix('.names').write_text('\n'.join(labels) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
