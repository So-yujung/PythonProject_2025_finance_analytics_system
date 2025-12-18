# PythonProject_2025_finance_analytics_system
Hanbat National University - Opensource Programming
Python Programming Project <Personal Finance Analytics System (PFAS)>

소비 데이터 통합 분석 시스템 Personal Finance Analytics System (PFAS)

1. 프로젝트 개요
PFAS는 사용자의 소비 내역을 단순히 기록하는 것을 넘어, 데이터를 기반으로 한 통찰력을 제공하는 통합 자산 관리 시스템입니다.
3단계 계층 구조의 카테고리 분류와 8종의 시각화 리포트를 통해 사용자가 자신의 소비 습관을 논리적으로 분석하고 개선할 수 있도록 설계되었습니다.
특히 지출에 대한 주관적 만족도 데이터를 결합하여 감정적 소비 패턴까지 파악할 수 있는 차별점을 가집니다.

2. 핵심 기능
지능형 소비 분류 : JSON 기반의 트리 구조를 활용하여 대분류-중분류-소분류로 이어지는 체계적인 지출 기록 지원
다각도 데이터 시각화 : Pandas와 Matplotlib을 활용해 항목별 비율, 날짜별 추이, 주간/월별 분석, 지출 규모 분포 등 8가지 전문 리포트 자동 생성
실시간 예산 관리 시스템 : 카테고리별 예산을 설정하고 실시간 지출액을 비교 분석하여 예산 초과 시 즉각적인 시각적 경고 제공
소비 만족도 진단 : 만족도가 낮은 지출 항목을 별도로 추출하여 불필요한 비용을 절감할 수 있는 피드백 루프 구축
데이터 필터링 분석 : 특정 기간이나 특정 카테고리만을 선별하여 심층적인 분석 리포트 생성 가능

3. 기술 스택
구분	          기술
언어	          Python 3.10+
백엔드	          Flask (Web Framework)
데이터베이스    	SQLite3
데이터 분석	    Pandas, Numpy
데이터 시각화	  Matplotlib
프론트엔드     	Bootstrap 5, HTML5, JavaScript, FontAwesome

4. 파일 시스템 구조
finance_analytics_system/web_server.py : Flask 애플리케이션의 메인 엔트리 포인트로 라우팅 및 비즈니스 로직 제어
data_analyzer.py : 데이터를 가공하여 시각화 차트를 생성하고 예산 상태를 계산하는 핵심 엔진
db_manager.py : 데이터베이스 스키마 정의, 초기화 및 CRUD 쿼리 처리
categories.json : 시스템의 근간이 되는 계층적 카테고리 데이터 구조 정의
generate_mock_data.py : 분석 기능 테스트를 위한 5개월 분량의 가상 데이터 생성 스크립트
templates/ : index.html, edit.html 등 웹 사용자 인터페이스용 템플릿
static/charts/ : 실시간으로 생성되는 시각화 리포트 이미지 저장소

5. 라이선스 (MIT License)
Copyright (c) 2025 Personal Finance Analytics System Contributors
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

6. 실행 방법

필수 라이브러리 설치: pip install flask pandas matplotlib numpy
가상 데이터 생성(초기 테스트용): python generate_mock_data.py
서버 실행: python web_server.py
웹 브라우저 접속: http://127.0.0.1:5000
