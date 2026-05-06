import oracledb
import os
from api.config_manager import ConfigManager
import api.mock_data as mock_data

class DBService:
    def __init__(self):
        self.config_mgr = ConfigManager()
        self.conn = None

    def _get_connection(self):
        config = self.config_mgr.get_db_config()
        if config['is_mock']:
            return None
        
        try:
            # 씬 모드로 접속 시도
            conn = oracledb.connect(
                user=config['user'],
                password=config['password'],
                dsn=f"{config['host']}:{config['port']}/{config['service_name']}"
            )
            return conn
        except Exception as e:
            print(f"DB Connection Error: {e}")
            return None

    def execute_query(self, query, params=None):
        conn = self._get_connection()
        if not conn:
            return None
        
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, params or [])
                columns = [col[0].lower() for col in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Query Execution Error: {e}")
            return None
        finally:
            conn.close()

    def get_dashboard_summary(self):
        query = """
        SELECT 
            (SELECT ROUND(VALUE/1000) FROM V$SYS_TIME_MODEL WHERE STAT_NAME = 'DB time') as db_time,
            (SELECT COUNT(*) FROM V$SESSION WHERE STATUS = 'ACTIVE' AND TYPE != 'BACKGROUND') as active_sessions,
            '53%' as drcp_usage, -- 예시: 실제로는 V$CPOOL_STATS 조회 필요
            (SELECT COUNT(*) FROM V$SQL WHERE CPU_TIME > 1000000) as alerts
        FROM DUAL
        """
        data = self.execute_query(query)
        if data:
            return {
                'db_time': data[0]['db_time'],
                'active_sessions': data[0]['active_sessions'],
                'drcp_usage': data[0]['drcp_usage'],
                'alerts': data[0]['alerts']
            }
        return mock_data.get_dashboard_summary()

    def get_drcp_status(self):
        # 실제 환경에서 V$CPOOL_STATS 조회가 안될 수도 있으므로 예외 처리 필요
        query = "SELECT * FROM V$CPOOL_STATS"
        data = self.execute_query(query)
        if data:
            return data[0]
        return mock_data.get_drcp_status()

    def get_top_sql(self):
        query = """
        SELECT sql_id, cpu_time, executions, 
               CASE WHEN executions > 0 AND (cpu_time/executions) > 100000 THEN '비효율적 실행 의심' ELSE '정상' END as issue
        FROM v$sql 
        ORDER BY cpu_time DESC 
        FETCH FIRST 10 ROWS ONLY
        """
        data = self.execute_query(query)
        return data if data else mock_data.get_top_sql()

    def get_blocking_sessions(self):
        query = """
        SELECT sid, blocking_session, event, wait_time
        FROM v$session 
        WHERE blocking_session IS NOT NULL
        """
        data = self.execute_query(query)
        return data if data else mock_data.get_blocking_sessions()

    def get_needs_tuning_queries(self):
        # 튜닝이 필요한 쿼리 목록 (샘플)
        return mock_data.get_needs_tuning_queries()
