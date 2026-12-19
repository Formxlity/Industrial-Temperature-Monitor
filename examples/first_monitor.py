"""从这里开始。只用列表、循环和条件判断回放 9 条温度记录。"""

temperatures = [60, 72, 80, 86, 90, 75, 65, 88, 60]
normal_count = 0
warning_count = 0
danger_count = 0
change_count = 0
last_status = None

for temp in temperatures:
    if 70 <= temp < 85:
        status = "警告"
        warning_count += 1
    elif temp >= 85:
        status = "危险"
        danger_count += 1
    else:
        status = "正常"
        normal_count += 1

    if status != last_status:
        print(f"{temp}°C  {status}")
        if last_status is not None:
            change_count += 1
        last_status = status

print(f"采样 {len(temperatures)} 次，状态变化 {change_count} 次")
print(f"正常 {normal_count} 次，警告 {warning_count} 次，危险 {danger_count} 次")
