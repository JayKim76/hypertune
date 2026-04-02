# 🚀 오라클 데이터베이스 고성능 튜닝 및 진단 가이드

본 가이드는 오라클 데이터베이스 애플리케이션의 성능을 극대화하고 시스템의 병목 현상을 진단 및 해소하기 위한 핵심 원칙과 모범 사례를 제공합니다.

## 1. 접속 및 리소스 최적화 (Connection Optimization)

데이터베이스 연결은 비용이 많이 드는 작업이므로, 다수의 동시 사용자를 처리하는 환경에서는 연결 관리를 최적화하는 것이 필수적입니다.

### 1.1 데이터베이스 상주 연결 풀링 (DRCP: Database Resident Connection Pooling)
DRCP는 수만 개의 동시 접속을 효율적으로 처리할 수 있도록 돕는 오라클의 강력한 기능입니다. 웹 애플리케이션이나 마이크로서비스처럼 짧은 시간 동안만 연결을 사용하고 반환하는 환경에 특히 적합합니다.

* **작동 원리:** 전용 서버(Dedicated Server) 프로세스의 풀을 데이터베이스 호스트 측에 생성하여 여러 애플리케이션이 공유할 수 있게 합니다. 연결 브로커(Connection Broker)가 클라이언트 요청을 풀링된 서버로 라우팅합니다.
* **주요 장점:** 전용 서버 방식과 달리, 유휴(Idle) 상태의 연결이 데이터베이스 메모리와 서버 프로세스 리소스를 점유하지 않으므로 메모리 소비가 기하급수적으로 감소합니다.
* **서버 설정 방법:** `DBMS_CONNECTION_POOL` 패키지를 사용하여 구성합니다.
  ```sql
  -- DRCP 시작 및 설정
  EXECUTE dbms_connection_pool.start_pool();
  EXECUTE dbms_connection_pool.configure_pool(
      minsize => 4, maxsize => 40, incrsize => 2, inactivity_timeout => 300
  );
  ```
* **클라이언트 설정:** 연결 문자열(Easy Connect) 끝에 `:pooled`를 추가하거나 TNS 설정의 `CONNECT_DATA` 섹션에 `(SERVER=POOLED)`를 지정합니다.
* **연결 클래스(Connection Class) 및 순수도(Purity):**
  * `Connection Class`: 연결을 논리적으로 그룹화하여 동일한 애플리케이션 간에만 세션이 공유되도록 파티셔닝합니다.
  * `Purity`: 이전 세션의 상태를 재사용할지(`SELF`), 완전히 새로운 세션을 요구할지(`NEW`) 결정하여 세션 재사용 효율성을 높입니다.

### 1.2 사전 생성 서버 프로세스 (Prespawned Server Processes)
오라클 데이터베이스는 전용 브로커 연결 모드나 스레드 실행 모드에서 서버 프로세스 풀을 사전에 생성(Prespawn)할 수 있습니다. 이를 통해 클라이언트가 데이터베이스 연결을 요청할 때 프로세스 생성 오버헤드를 줄이고 연결 응답 속도를 향상시킬 수 있습니다.

---

## 2. SQL 튜닝 및 최적화 (SQL Tuning)

애플리케이션 성능 병목의 대부분은 비효율적인 SQL 실행에서 발생합니다. 데이터베이스 엔진이 SQL을 효율적으로 처리할 수 있도록 설계해야 합니다.

### 2.1 리터럴 값 대신 바인드 변수 사용 (Bind Variables)
가장 흔하면서도 치명적인 성능 저하 원인은 바인드 변수 대신 리터럴 문자열을 사용하여 SQL을 매번 새로 하드 파싱(Hard Parsing)하게 만드는 것입니다.

* **하드 파싱 방지:** SQL 구문 분석은 CPU를 많이 소모하는 작업입니다. 바인드 변수를 사용하면 공유 풀(Shared Pool) 및 라이브러리 캐시에서 기존 실행 계획을 재사용하는 소프트 파싱(Soft Parse)을 유도할 수 있습니다.
* **대안 (`CURSOR_SHARING`):** 애플리케이션 코드를 당장 수정하기 어렵다면, 초기화 파라미터 `CURSOR_SHARING`을 `FORCE`로 설정하여 데이터베이스가 자동으로 리터럴을 바인드 변수로 변환하게 할 수 있습니다.

### 2.2 SQL 프로파일 (SQL Profiles)
SQL 프로파일은 특정 SQL 문에 대한 실행 계획을 개선하기 위해 옵티마이저가 사용하는 보조 정보(통계 등)의 집합입니다.

* **특징:** 개별 실행 계획을 직접 강제하는 것이 아니라, 옵티마이저의 카디널리티(Cardinality)와 선택도(Selectivity) 예측을 교정하여 더 나은 계획을 수립하도록 유도합니다. 힌트(Hints)와 달리 애플리케이션 소스 코드를 수정할 필요가 없으며 사용자에게 투명하게 작동합니다.
* **적용 방법:** ADDM의 식별 결과나 수동으로 생성한 SQL 튜닝 세트(STS)를 기반으로 SQL Tuning Advisor(ASTA)가 분석을 수행한 후 프로파일 적용을 권장합니다.
* **팁:** `FORCE_MATCHING`을 'yes'로 설정하면 리터럴 값을 바인드 변수로 정규화하여 동일한 텍스트를 가진 모든 SQL 문에 프로파일을 적용할 수 있습니다. 또한, 테스트 환경에서 생성한 프로파일을 프로덕션 환경으로 전송(Transport)하는 것도 가능합니다.

---

## 3. 성능 진단 및 모니터링 (Performance Diagnostics)

정확한 성능 개선을 위해서는 증상이 아닌 근본 원인을 파악해야 합니다. 오라클은 이를 위한 강력한 자동화 진단 프레임워크를 제공합니다.

### 3.1 AWR (Automatic Workload Repository)
AWR은 데이터베이스의 성능 통계를 주기적(기본 1시간)으로 자동 수집하여 저장하는 저장소입니다.

* **성능 비교 (Compare Periods Report):** 성능이 좋았던 과거 시간대(Baseline)와 성능 저하가 발생한 현재 시간대의 스냅샷을 비교하는 보고서를 생성하여, 변경된 설정이나 대기 이벤트, 리소스 사용량을 정확히 식별할 수 있습니다.
* **보고서 생성:** Cloud Control을 사용하거나 시스템의 `@$ORACLE_HOME/rdbms/admin/awrrpt.sql`, `awrddrpt.sql` 스크립트를 직접 실행하여 HTML/Text 형식의 진단 보고서를 추출할 수 있습니다.

### 3.2 ADDM (Automatic Database Diagnostic Monitor)
ADDM은 AWR 데이터를 정기적으로 자동 분석하여 성능 문제의 근본 원인을 파악하고 구체적인 해결책을 제시하는 진단 도구입니다.

* **DB Time 기반 분석:** ADDM 분석의 핵심 목표는 비유휴(non-idle) 사용자 세션의 누적 처리 시간인 **DB Time**을 줄이는 것입니다. CPU 병목 현상, 과도한 I/O, 메모리 구조(SGA, PGA) 크기 부족, 고부하 SQL 문 등을 자동으로 식별합니다.
* **해결책 권장:** 하드웨어 증설, 스키마 변경, DB 파라미터 튜닝뿐만 아니라 바인드 변수 사용과 같은 애플리케이션 레벨의 로직 수정까지 권장 항목(Rationale & Action)으로 제공합니다.
* **Real-Time ADDM:** 데이터베이스가 응답하지 않거나 행(Hung)이 걸렸을 때, 데이터베이스 재시작 없이 메모리 내 데이터를 활용하여 교착 상태나 공유 풀 경합 등의 문제를 실시간으로 진단합니다.

### 3.3 대기 이벤트 및 V$ 뷰를 통한 수동 진단
자동 진단 도구 외에도 DBA는 다양한 `V$` 동적 성능 뷰와 대기 이벤트(Wait Events) 통계를 통해 실시간 병목 현상을 파악할 수 있습니다.

* **주요 대기 이벤트 문제 해결:**
  * `buffer busy waits`: 블록 경합 문제. 자동 세그먼트 공간 관리(ASSM) 적용 고려.
  * `db file scattered read`: 다중 블록 읽기 (주로 Full Table Scan 시 발생). 누락된 인덱스 확인 필요.
  * `db file sequential read`: 단일 블록 읽기 (주로 인덱스 스캔 시 발생). I/O 속도나 비효율적인 인덱스 튜닝 필요.
* **필수 튜닝 쿼리 (예시):**
  * **CPU 과다 사용 SQL 찾기:**
    ```sql
    SELECT sql_id, cpu_time, elapsed_time, executions
    FROM v$sql ORDER BY cpu_time DESC FETCH FIRST 10 ROWS ONLY;
    ```
  * **블로킹 세션(Locking) 확인:**
    ```sql
    SELECT blocking_session, sid, serial#, wait_class, event
    FROM v$session WHERE blocking_session IS NOT NULL;
    ```
  * **실행 계획 확인:**
    ```sql
    SELECT * FROM table(DBMS_XPLAN.DISPLAY_CURSOR('&sql_id'));
    ```
