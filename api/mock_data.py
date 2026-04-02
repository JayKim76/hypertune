import random

def get_dashboard_summary():
    return {
        'db_time': random.randint(100, 500),
        'active_sessions': random.randint(10, 100),
        'drcp_usage': f"{random.randint(20, 80)}%",
        'alerts': random.randint(0, 5)
    }

def get_drcp_status():
    return {
        'status': 'ACTIVE',
        'pool_size': 40,
        'active_connections': random.randint(5, 35),
        'idle_connections': random.randint(5, 10),
        'wait_count': random.randint(0, 2)
    }

def get_top_sql():
    # Mocking v$sql data focusing on literal usages or high cpu
    return [
        {'sql_id': '43d5xkj91vzp2', 'cpu_time': 945020, 'executions': 1500, 'issue': '리터럴 변수 사용 의심 (Hard Parse)'},
        {'sql_id': '8m7c1q0w3nxy8', 'cpu_time': 820100, 'executions': 200, 'issue': '비효율적 인덱스 스캔 (SQL 프로파일 권장)'},
        {'sql_id': '2vqz1l5d8x9p3', 'cpu_time': 500300, 'executions': 50, 'issue': '정상'},
        {'sql_id': '0j98kloq2z4d1', 'cpu_time': 210000, 'executions': 12000, 'issue': '정상'}
    ]

def get_blocking_sessions():
    return [
        {'sid': 102, 'blocking_session': 45, 'event': 'buffer busy waits', 'wait_time': 120},
        {'sid': 88, 'blocking_session': 45, 'event': 'enq: TX - row lock contention', 'wait_time': 250}
    ]

def get_needs_tuning_queries():
    return [
        {
            'sql_id': '43d5xkj91vzp2', 
            'sql_text': "SELECT * FROM orders WHERE status = 'COMPLETED' AND created_at > sysdate - 7",
            'issue_summary': '과도한 리터럴 사용으로 인한 하드 파싱 (CPU 1위)',
            'cpu_time': '945,020 ms',
            'current_cost': 15800
        },
        {
            'sql_id': '8m7c1q0w3nxy8', 
            'sql_text': 'SELECT e.name, d.department_name FROM employees e INNER JOIN departments d ON e.dept_id = d.id WHERE e.salary > 50000',
            'issue_summary': 'Table Access Full 의심 (옵티마이저 오판)',
            'cpu_time': '820,100 ms',
            'current_cost': 45200
        },
        {
            'sql_id': '7xzt4b2m9f6a1', 
            'sql_text': 'SELECT COUNT(*) FROM user_logs WHERE action_type = 1 and login_ip = :ip',
            'issue_summary': '인덱스 누락으로 인한 I/O 대기',
            'cpu_time': '400,000 ms',
            'current_cost': 31000
        }
    ]
