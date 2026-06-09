import requests
import json

base_url = "http://localhost:8000"

print("=" * 60)
print("人力资源试用期跟进服务 - API测试")
print("=" * 60)

print("\n1. 测试健康检查")
resp = requests.get(f"{base_url}/health")
print(f"   状态码: {resp.status_code}")
print(f"   响应: {resp.json()}")

print("\n2. 获取所有试用档案")
resp = requests.get(f"{base_url}/api/v1/probation")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   员工数量: {len(data)}")
for item in data:
    print(f"   - {item['employee_name']} ({item['employee_id']}) - {item['department']} - 状态: {item['status']}")

print("\n3. 获取员工E001详情")
resp = requests.get(f"{base_url}/api/v1/probation/employee/E001")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   员工: {data['employee_name']} - {data['position']}")
print(f"   试用期: {data['probation_start_date']} 至 {data['probation_end_date']}")

print("\n4. 获取员工E001的阶段目标")
resp = requests.get(f"{base_url}/api/v1/stage-goals/probation/1")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   阶段目标数量: {len(data)}")
for goal in data:
    print(f"   - {goal['stage_name']}: {goal['status']} - 完成率: {goal['completion_rate']}%")

print("\n5. 获取员工E001的评价")
resp = requests.get(f"{base_url}/api/v1/evaluations/probation/1")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   评价数量: {len(data)}")
for eval_item in data:
    print(f"   - {eval_item['evaluation_type']} - {eval_item['evaluator_name']}: {eval_item['score']}分")

print("\n6. 获取员工E001的沟通记录")
resp = requests.get(f"{base_url}/api/v1/communications/probation/1")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   沟通记录数量: {len(data)}")
for comm in data:
    print(f"   - {comm['communication_date']} - {comm['communication_type']} - {comm['communicator']}")

print("\n7. 获取员工E001的转正材料")
resp = requests.get(f"{base_url}/api/v1/materials/probation/1")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   材料数量: {len(data)}")
for mat in data:
    print(f"   - {mat['material_type']}: {mat['material_name']} - {'已审核' if mat['is_approved'] else '待审核'}")

print("\n8. 测试待办筛选 - 技术部")
resp = requests.get(f"{base_url}/api/v1/todo/filter", params={"department": "技术部"})
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   技术部员工数量: {len(data)}")

print("\n9. 测试提醒接口")
resp = requests.get(f"{base_url}/api/v1/todo/reminders")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   即将到期: {len(data['expiring_soon'])}人")
print(f"   待提交评价: {len(data['pending_evaluation'])}人")
print(f"   评分异常: {len(data['abnormal_score'])}人")

print("\n10. 测试即将到期接口 (未来15天)")
resp = requests.get(f"{base_url}/api/v1/todo/expiring-soon", params={"days": 15})
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   未来15天到期: {len(data)}人")
for item in data:
    print(f"   - {item['employee_name']} - 到期日: {item['probation_end_date']}")

print("\n11. 测试试用期摘要 - 员工E001")
resp = requests.get(f"{base_url}/api/v1/summary/employee/E001")
print(f"   状态码: {resp.status_code}")
data = resp.json()
print(f"   员工: {data['employee_name']}")
print(f"   当前状态: {data['current_status']}")
print(f"   剩余天数: {data['days_remaining']}天")
print(f"   综合评分: {data['overall_score']}")
print(f"   阶段目标完成: {data['completed_goals']}/{data['total_goals']}")
print(f"   沟通记录数: {data['total_communications']}")
print(f"   风险标签数量: {len(data['risk_tags'])}")
for tag in data['risk_tags']:
    print(f"   - [{tag['level']}] {tag['tag']}: {tag['description']}")
print(f"   评分趋势数量: {len(data['score_trend'])}")
for trend in data['score_trend']:
    print(f"   - {trend['stage']} - {trend['evaluation_type']}: {trend['score']}分")

print("\n" + "=" * 60)
print("API测试完成！")
print("=" * 60)
