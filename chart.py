"""用标准库生成静态 SVG，浏览器和 GitHub 都能直接显示。"""

from math import ceil, floor


def draw_chart(records, changes, warning, danger, path):
    temps = [row[2] for row in records]
    if not temps:
        raise ValueError("需要至少一条温度读数")
    high = ceil((max(max(temps), danger) + 8) / 10) * 10
    low = floor((min(min(temps), warning) - 5) / 10) * 10

    def y(temp):
        return round(132 + 254 * (high - temp) / (high - low))

    colors = {"正常": "#60dfbc", "警告": "#ffcb69", "危险": "#ff827a"}
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 464" '
        'width="1080" height="464" role="img">',
        f'<title>模拟电机 A01，{len(temps)} 次采样，状态变化 {changes} 次</title>',
        '<rect width="1080" height="464" rx="22" fill="#0e1d2d"/>',
        '<g font-family="Segoe UI, Microsoft YaHei, sans-serif" fill="#f3f7fb">',
        '<rect x="46" y="37" width="5" height="55" rx="2" fill="#60dfbc"/>',
        '<text x="68" y="53" fill="#88b8cf" font-size="16" letter-spacing="3">MOTORCHECK   /   A01</text>',
        '<text x="66" y="91" font-size="28" font-weight="bold">电机温度模拟记录</text>',
    ]
    for i, (label, value) in enumerate([
        ("采样次数", len(temps)), ("峰值温度", f"{max(temps)}°C"), ("状态变化", changes)
    ]):
        x = 645 + i * 150
        parts.append(f'<text x="{x}" y="49" fill="#aac2d5" font-size="16">{label}</text>')
        parts.append(f'<text x="{x}" y="90" font-size="34" font-weight="600">{value}</text>')

    for label, top, bottom in [("危险", high, danger), ("警告", danger, warning),
                                ("正常", warning, low)]:
        color = colors[label]
        parts.append(f'<rect x="48" y="{y(top)}" width="886" height="{y(bottom)-y(top)}" '
                     f'fill="{color}" opacity="0.075"/>')
        middle = (y(top) + y(bottom)) // 2
        parts.append(f'<text x="957" y="{middle+6}" font-size="17" fill="{color}">{label}</text>')
    for temp, color in [(danger, colors["危险"]), (warning, colors["警告"])]:
        parts.append(f'<path d="M48 {y(temp)} H934" stroke="{color}" stroke-dasharray="5 6" opacity=".7"/>')
        parts.append(f'<text x="957" y="{y(temp)+6}" fill="#c0d2df" font-size="16">{temp}°C</text>')

    xs = [round(86 + 810 * i / max(1, len(temps)-1)) for i in range(len(temps))]
    points = " ".join(f"{x},{y(t)}" for x, t in zip(xs, temps))
    parts.append(f'<polyline points="{points}" fill="none" stroke="#c2e4f4" '
                 'stroke-linejoin="round" stroke-width="3"/>')
    for x, (n, _, temp, status, _) in zip(xs, records):
        parts.append(f'<circle cx="{x}" cy="{y(temp)}" r="7" fill="{colors[status]}" '
                     'stroke="#0e1d2d" stroke-width="3"/>')
        parts.append(f'<text x="{x}" y="{y(temp)-15}" text-anchor="middle" '
                     f'font-size="19" font-weight="bold">{temp}°</text>')
        parts.append(f'<text x="{x}" y="418" text-anchor="middle" '
                     f'font-size="16" fill="#aac2d5">{n:02}</text>')
    parts.append('<text x="957" y="418" font-size="16" fill="#aac2d5">序号</text></g></svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")
