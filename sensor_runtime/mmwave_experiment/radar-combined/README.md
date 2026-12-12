# IWRL6432 통합 웹 뷰어

Rubik Pi의 한 UART 스트림에서 사람 추적과 정지 반사를 함께 관측한다. 정지 반사를 유지하는 기존 프로필을 쓰며, 사람 추적은 레이더의 추적 출력, 점유 판정은 기존 Rubik Pi 계산을 사용한다. 같은 프레임을 항공뷰와 회전 가능한 3D 뷰로 표시한다.

## 실행

~~~bash
cd sensor_runtime/mmwave_experiment   # 제출본 맨 위 폴더에서
python3 -B radar-combined/run.py
~~~

점유 중인 기존 UART 수집기를 종료한 뒤 사용한다. VS Code Remote SSH에서 8988번 포트를 포워딩하면 브라우저 주소는 http://127.0.0.1:8988/ 이다. 체크박스로 두 뷰를 각각 끌 수 있고, 3D 화면은 드래그하거나 포커스한 상태에서 방향키로 돌린다. 표시 항목의 사람 추적과 정지 점유는 각각 켜고 끌 수 있다. 측정값은 파일에 저장하지 않는다. Ctrl+C로 종료한다.

## 실측 캡처 재생

~~~bash
python3 -B radar-combined/run.py --replay tracking
python3 -B radar-combined/run.py --replay obstacle
~~~

각 명령은 별개의 기존 실측 캡처를 재생한다. 실시간 수집이나 다른 뷰어와 웹 포트가 겹치면 --web-port 옵션으로 별도 포트를 선택한다.
