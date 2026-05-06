import time
import random

class AITuningService:
    def __init__(self, api_key=None, provider="mock"):
        """
        초기화 메서드. 추후 "openai" 나 "ollama" 등을 provider로 받을 수 있도록 설계
        """
        self.provider = provider
        self.api_key = api_key

    def _call_real_llm(self, sql_text):
        # 실제 LLM 연동 시 이곳에 구현
        pass

    def get_tuning_suggestions(self, sql_id, sql_text):
        """
        SQL 쿼리를 받아 여러 관점의 튜닝 제안을 반환합니다.
        """
        # AI 호출을 시뮬레이션하기 위한 지연
        # time.sleep(1.5) 

        if self.provider == "mock":
            return self._get_mock_suggestions(sql_id)
        else:
            return self._call_real_llm(sql_text)

    def _get_mock_suggestions(self, sql_id):
        # 임의로 현재 코스트를 계산해보기 위한 조회 (실제로는 매개변수로 받거나 DB에서 조회)
        from api.mock_data import get_needs_tuning_queries
        current_cost = 0
        for q in get_needs_tuning_queries():
            if q['sql_id'] == sql_id:
                current_cost = q['current_cost']
                break
        
        # 만약 찾지 못했으면 임의의 큰 값 지정
        if current_cost == 0:
            current_cost = 50000

        return {
            "sql_id": sql_id,
            "current_cost": current_cost,
            "suggestions": [
                {
                    "type": "Index Optimization",
                    "title": "인덱스 최적화",
                    "description": "다중 컬럼 인덱스 생성을 통해 인덱스 스캔 효율을 높입니다.",
                    "details": "현재 WHERE 절에서 `status`와 `created_at` 컬럼이 함께 사용되고 있습니다. 이 두 컬럼을 결합한 컴포지트 인덱스를 사용하면 Table Access Full을 방지할 수 있습니다.",
                    "code_snippet": "CREATE INDEX idx_orders_status_date ON orders(status, created_at);",
                    "expected_cost": int(current_cost * 0.15) # 85% 감소
                },
                {
                    "type": "SQL Rewrite",
                    "title": "리터럴 제거 및 쿼리 재작성",
                    "description": "하드 파싱을 줄이고 실행 계획 재사용률을 높입니다.",
                    "details": "조건절에 하드코딩된 리터럴 값('COMPLETED')이 식별되었습니다. 이로 인해 메모리(Shared Pool) 낭비가 발생하므로 바인드 변수로 변경하세요.",
                    "code_snippet": "SELECT * FROM orders WHERE status = :status_val AND created_at > :start_date;",
                    "expected_cost": int(current_cost * 0.4) # 60% 감소
                },
                {
                    "type": "Hint & Profile",
                    "title": "힌트 및 조인 방식 변경",
                    "description": "옵티마이저가 잘못된 조인을 선택하는 것을 방지합니다.",
                    "details": "데이터 분포 상 Nested Loop 조인보다 Hash Join이 유리한 구간입니다. 힌트를 사용하여 옵티마이저의 계획을 강제하거나 SQL Profile을 적용할 수 있습니다.",
                    "code_snippet": "SELECT /*+ HASH_JOIN(o c) */ * FROM orders o JOIN customers c ON ...",
                    "expected_cost": int(current_cost * 0.25) # 75% 감소
                }
            ]
        }
