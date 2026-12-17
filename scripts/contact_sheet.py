import json
from pathlib import Path
import shutil
import subprocess


def select(images, slots):
    available = {i['src']: i for i in images if not i.get('wip')}
    tiles = []
    for index, slot in enumerate(slots):
        for entry in slot:
            if entry['src'] in available:
                tiles.append(available.pop(entry['src']) | entry)
                break
        else:
            raise ValueError(f'No finished image for contact sheet slot {index + 1}')
    if len(tiles) != 8:
        raise ValueError('Expected eight contact sheet slots')
    return tiles


def crop(image, width):
    w, h = image['width'], image['height']
    zoom = image.get('zoom', 1)
    if zoom < 1:
        raise ValueError('Zoom must be at least 1')
    scale = min(w / width, h / 312) / zoom
    cw, ch = round(width * scale), round(312 * scale)
    x = min(w - cw, max(0, round(image.get('x', 0.5) * w - cw / 2)))
    y = min(h - ch, max(0, round(image.get('y', 0.5) * h - ch / 2)))
    return f'{cw}x{ch}+{x}+{y}'


def build():
    root = Path('dist/generated')
    images = json.loads((root / 'data.json').read_text())
    slots = json.loads(Path(__file__).with_name('contact-sheet.json').read_text())
    command = [shutil.which('magick') or 'convert', '-size', '1200x630', 'xc:#08090a']
    for i, tile in enumerate(select(images, slots)):
        row, col = divmod(i, 4)
        width = (279, 312, 312, 279)[col]
        left = (0, 285, 603, 921)[col]
        source = root / 'fullres' / (tile['src'] + '.png')
        command.extend([
            '(', source, '-crop', crop(tile, width), '+repage', '-filter', 'Lanczos',
            '-resize', f'{width}x312!', ')', '-geometry', f'+{left}+{318 * row}', '-composite',
        ])
    command.extend(['-strip', '-sampling-factor', '4:4:4', '-quality', '95', root / 'social/contact-sheet.jpg'])
    subprocess.run(command, check=True)


if __name__ == '__main__':
    build()
