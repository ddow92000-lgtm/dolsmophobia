# -*- coding: utf-8 -*-
"""
돌스모포비아
Windows GUI / Python 3.10+
No third-party runtime dependencies (Tkinter is included with standard Python).
"""
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys

APP_TITLE = "돌스모포비아"
VERSION = "1.5.0"

EVIDENCE = ["EMF", "UV", "주파수", "오브", "서늘함", "라이팅", "도트"]
# Display labels mapped to the legacy evidence keys used by the ghost database.
EVIDENCE_KEY = {"EMF":"EMF 5", "UV":"자외선 (UV)", "주파수":"영혼 상자",
                "오브":"고스트 오브", "서늘함":"빙점 온도", "라이팅":"고스트 라이팅", "도트":"DOTS"}

# Evidence combinations cross-checked against the Nov. 18, 2026 roster.
GHOSTS = [
    ("아스왕", ["고스트 라이팅","빙점 온도","DOTS"],
     "처음에는 느리지만 시야를 확보하면 매우 빠르게 가속한다. 공식 은신처 안의 플레이어를 죽이지 못한다.",
     "시야 확보 후 가속이 빠른지 확인하고, 공식 은신처에서 안전한지 관찰."),
    ("밴시", ["자외선 (UV)","고스트 오브","DOTS"],
     "계약 시작 시 특정 플레이어 한 명을 목표로 정한다. 목표가 아닌 플레이어는 목표가 살아 있는 동안 공격 대상이 아니다. 소리탐지기에서 특유의 비명이 들릴 수 있다.",
     "팀원 한 명만 계속 추적하는지 확인하고 소리탐지기로 비명을 확인."),
    ("다얀", ["EMF 5","영혼 상자","고스트 오브"],
     "근처 플레이어가 움직이면 빠르고, 가만히 있으면 느려진다.",
     "유령 근처에서 움직였다 멈추며 사냥 속도를 비교."),
    ("데일드가스트", ["EMF 5","고스트 라이팅","DOTS"],
     "사냥 시작 시 매우 빠르다. 사냥이 아닐 때 고유한 물건 상호작용이 누적될수록 느려지며, 사냥 종료 후 속도가 초기화된다.",
     "사냥 사이에 서로 다른 물건을 움직여 두고 다음 사냥 속도를 비교."),
    ("데몬", ["자외선 (UV)","고스트 라이팅","빙점 온도"],
     "사냥 시작 정신력 기준이 높고, 특수 사냥은 정신력과 무관하게 발생할 수 있다. 사냥 재사용 대기시간이 짧고 십자가 범위가 넓다.",
     "정신력이 높은데 사냥하는지, 사냥 직후 재사냥하는지 관찰."),
    ("데오겐", ["영혼 상자","고스트 라이팅","DOTS"],
     "사냥 중 플레이어 위치를 항상 안다. 멀리서는 빠르지만 가까워질수록 매우 느려진다.",
     "숨지 말고 장애물을 끼고 돌며 가까워질 때 속도가 크게 줄어드는지 확인."),
    ("갈루", ["EMF 5","영혼 상자","자외선 (UV)"],
     "평온·분노·약화 상태가 있으며 상태에 따라 속도와 장비 상호작용이 달라진다. 향초, 소금, 십자가 등으로 상태가 변할 수 있다.",
     "장비 사용 전후로 사냥 속도나 소금·십자가 반응이 바뀌는지 확인."),
    ("고료", ["EMF 5","자외선 (UV)","DOTS"],
     "선호 방을 바꾸지 않는 편이며 DOTS 실루엣은 비디오 카메라로만 확인할 수 있다.",
     "방을 비운 뒤 카메라로 DOTS를 관찰하고 선호 방 이동 여부를 기록."),
    ("한투", ["자외선 (UV)","고스트 오브","빙점 온도"],
     "추운 곳에서 빨라지고 따뜻한 곳에서 느려진다. 퓨즈가 꺼진 상태의 사냥에서 입김이 보인다. 퓨즈를 직접 켤 수 없다.",
     "퓨즈와 방 온도에 따른 사냥 속도를 비교. 퓨즈를 켜는 행동은 하지 못함."),
    ("진", ["EMF 5","자외선 (UV)","빙점 온도"],
     "퓨즈가 켜져 있고 플레이어와 일정 거리 이상 떨어져 시야가 확보되면 빠르게 달릴 수 있다. 퓨즈를 직접 내릴 수 없다.",
     "퓨즈를 켜 둔 상태에서 거리와 시야에 따른 속도 변화를 확인."),
    ("코르모스", ["영혼 상자","자외선 (UV)","고스트 오브"],
     "시야가 아닌 플레이어의 발소리를 감지해 추적할 수 있다. 달리기·걷기·웅크리기에 따라 소리 감지 거리가 다르다.",
     "소리를 내며 이동할 때 추적하는지, 웅크려 소리를 줄이면 반응이 달라지는지 확인."),
    ("메어", ["영혼 상자","고스트 오브","고스트 라이팅"],
     "전등을 직접 켤 수 없다. 어두운 곳에서 사냥 기준이 높고, 플레이어가 가까이서 전등을 켜면 빠르게 끌 수 있다.",
     "전등을 켰을 때 바로 끄는지 반복 관찰. 전등을 스스로 켜는지 확인."),
    ("모로이", ["영혼 상자","고스트 라이팅","빙점 온도"],
     "정신력이 낮을수록 사냥 속도가 빨라진다. 초자연적인 소리를 들으면 저주에 걸려 정신력이 더 빨리 감소하며 향초에 눈이 먼 시간이 길다.",
     "정신력 변화에 따른 사냥 속도를 비교하고, 저주 후 정신력 감소를 확인."),
    ("마일링", ["EMF 5","자외선 (UV)","고스트 라이팅"],
     "사냥 중 발소리와 초자연적 소리가 들리는 거리가 다른 유령보다 짧다.",
     "전자기기 교란은 들리는데 발소리는 가까이 와야 들리는지 확인."),
    ("오바케", ["EMF 5","자외선 (UV)","고스트 오브"],
     "사냥 중 순간적으로 다른 유령 모습으로 변할 수 있다. UV 흔적이 특이하거나 흔적을 남기지 않을 때도 있다.",
     "사냥 중 모델이 순간 변하는지, UV 흔적 모양과 지속시간을 관찰."),
    ("오밤보", ["자외선 (UV)","고스트 라이팅","DOTS"],
     "평온 상태와 공격 상태를 오가며 상태에 따라 사냥 속도와 사냥 시작 정신력 기준이 달라진다.",
     "시간이 지나면서 사냥 속도와 공격성이 주기적으로 달라지는지 확인."),
    ("오니", ["EMF 5","빙점 온도","DOTS"],
     "플레이어 근처에서 활동성이 높다. 안개 형태의 유령 이벤트를 하지 않으며 사냥 중 모습을 비교적 자주 보여준다.",
     "사냥 중 깜빡임이 적고 유령 모습이 오래 보이는지 관찰."),
    ("원령", ["영혼 상자","고스트 오브","빙점 온도"],
     "불꽃이 꺼질 때 사냥을 시도할 수 있다. 주변의 불꽃은 사냥을 막는 역할을 할 수 있으며 불꽃을 여러 번 끄면 위험해진다.",
     "유령 근처에 촛불을 두고 꺼지는 횟수와 사냥 시점을 기록."),
    ("팬텀", ["영혼 상자","자외선 (UV)","DOTS"],
     "사진을 찍으면 사진에서 사라진다. 사냥 중 깜빡임이 길고 유령을 바라보면 정신력이 감소한다.",
     "유령 사진을 찍어 사진 속 모습이 사라지는지 확인."),
    ("폴터가이스트", ["영혼 상자","자외선 (UV)","고스트 라이팅"],
     "주변 물건을 여러 개 한꺼번에 던질 수 있다. 물건이 많은 장소에서 능력이 두드러진다.",
     "물건을 모아두고 한 번에 여러 개가 튀는지 관찰."),
    ("라이주", ["EMF 5","고스트 오브","DOTS"],
     "작동 중인 전자기기 근처에서 사냥 속도가 빨라지고 전자기기 교란 범위가 넓어진다.",
     "유령 주변 전자기기를 켜고 끄며 사냥 속도 차이를 비교."),
    ("레버넌트", ["고스트 오브","고스트 라이팅","빙점 온도"],
     "플레이어를 발견하지 못하면 매우 느리지만 발견하면 매우 빠르게 가속한다.",
     "숨은 상태와 발견된 상태의 발소리 속도 차이를 확인."),
    ("셰이드", ["EMF 5","고스트 라이팅","빙점 온도"],
     "플레이어와 같은 방에 있으면 사냥하지 못하며 활동성이 낮은 편이다.",
     "유령방에 들어가 있을 때 활동이 멈추고 나가면 재개되는지 관찰."),
    ("스피릿", ["EMF 5","영혼 상자","고스트 라이팅"],
     "특별한 사냥 능력은 없다. 향초에 의해 사냥이 막히는 시간이 일반 유령보다 길다.",
     "향초 사용 후 3분 동안 사냥이 없는지 확인."),
    ("타예", ["고스트 오브","고스트 라이팅","DOTS"],
     "초반에는 빠르고 공격적이지만 시간이 지나며 나이를 먹어 점점 느려지고 사냥 기준도 낮아진다.",
     "초반과 후반 사냥 속도를 비교."),
    ("미믹", ["영혼 상자","자외선 (UV)","빙점 온도"],
     "다른 유령의 능력을 흉내 낸다. 고스트 오브가 가짜 추가 증거로 나타날 수 있다.",
     "행동이 시간에 따라 바뀌는지 확인. 오브가 보여도 실제 증거 3개와 함께 재검증."),
    ("트윈스", ["EMF 5","영혼 상자","빙점 온도"],
     "서로 다른 위치에서 상호작용할 수 있으며 사냥 속도가 빠른 유형과 느린 유형으로 나뉜다.",
     "멀리 떨어진 두 위치의 상호작용과 두 가지 사냥 속도를 확인."),
    ("레이스", ["EMF 5","영혼 상자","DOTS"],
     "소금을 밟지 않으며 플레이어 근처로 순간이동할 수 있다. 순간이동은 사냥 중에는 발생하지 않는다.",
     "소금을 여러 곳에 뿌려도 밟지 않는지 확인."),
    ("요괴", ["영혼 상자","고스트 오브","DOTS"],
     "근처에서 말을 하면 사냥 위험이 커진다. 사냥 중 소리와 전자기기 감지 범위가 짧다.",
     "유령 근처에서 대화했을 때 반응하는지, 사냥 중 가까운 거리에서만 소리를 듣는지 확인."),
    ("유레이", ["고스트 오브","빙점 온도","DOTS"],
     "특수 능력으로 문을 완전히 닫으며 정신력을 감소시킨다. 향초를 사용하면 일정 시간 선호 방에 묶어둘 수 있다.",
     "열린 문이 특이하게 완전히 닫히는지, 현관문이 움직이는지 확인."),
]

# Observation catalog: field checklist for v1.5.0; independent traits may overlap.
# Weights only rank candidates; observations never hard-eliminate ghosts.
OBSERVATIONS = [('초반·사냥',
  '헌팅 시작이 빠름',
  {'데몬': 3, '오밤보': 2, '메어': 2, '요괴': 2, '원령': 2, '라이주': 2, '밴시': 1, '모로이': 1, '타예': 2},
  None,
  '정신력·조명·전자기기·불꽃 등 사냥 조건을 함께 확인'),
 ('전기·조명',
  '유령이 퓨즈를 끔',
  {'아스왕': 2,
   '밴시': 2,
   '다얀': 2,
   '데일드가스트': 2,
   '데몬': 2,
   '데오겐': 2,
   '갈루': 2,
   '고료': 2,
   '한투': 3,
   '코르모스': 2,
   '메어': 2,
   '모로이': 2,
   '마일링': 2,
   '오바케': 2,
   '오밤보': 2,
   '오니': 2,
   '원령': 2,
   '팬텀': 2,
   '폴터가이스트': 2,
   '라이주': 2,
   '레버넌트': 2,
   '셰이드': 2,
   '스피릿': 2,
   '타예': 2,
   '미믹': 2,
   '트윈스': 2,
   '레이스': 2,
   '요괴': 2,
   '유레이': 2},
  None,
  '진은 퓨즈를 직접 끌 수 없음. 한투는 퓨즈를 끌 가능성이 더 높음'),
 ('전기·조명',
  '유령이 퓨즈를 켬',
  {'아스왕': 2,
   '밴시': 2,
   '다얀': 2,
   '데일드가스트': 2,
   '데몬': 2,
   '데오겐': 2,
   '갈루': 2,
   '고료': 2,
   '진': 2,
   '코르모스': 2,
   '메어': 2,
   '모로이': 2,
   '마일링': 2,
   '오바케': 2,
   '오밤보': 2,
   '오니': 2,
   '원령': 2,
   '팬텀': 2,
   '폴터가이스트': 2,
   '라이주': 2,
   '레버넌트': 2,
   '셰이드': 2,
   '스피릿': 2,
   '타예': 2,
   '미믹': 2,
   '트윈스': 2,
   '레이스': 2,
   '요괴': 2,
   '유레이': 2},
  None,
  '한투는 퓨즈를 직접 켤 수 없음'),
 ('전기·조명', '전등을 켜자마자 끄는 행동을 함', {'메어': 5}, None, '전등을 켠 직후 반복해서 꺼지는지 관찰'),
 ('전기·조명', '전등을 파괴하는 행동이 잦음', {'메어': 2}, None, '전구 파손은 맵·전등 상태와 기회에 영향을 받으므로 반복 관찰'),
 ('사냥·외형', '사냥 중 유령의 실체가 잘 보임', {'오니': 5}, None, '오니는 사냥 중 실체화 비율이 높아 비교적 오래 보임'),
 ('사냥·외형', '사냥 중 유령의 실체가 잘 보이지 않음', {'팬텀': 5}, None, '팬텀은 사냥 중 비실체화 구간이 상대적으로 김'),
 ('사냥·외형', '사냥 중 유령의 외형이 변함', {'오바케': 5}, None, '깜빡이는 순간 다른 유령 모델로 바뀌는지 관찰'),
 ('사냥·청각', '사냥 중 발소리와 숨소리가 잘 들리지 않음', {'마일링': 5}, None, '전자기기 교란음은 들리는데 발소리는 가까이 와야 들리는지 확인'),
 ('정신력',
  '특정 플레이어의 정신력이 크게 감소함',
  {'밴시': 3, '팬텀': 2, '폴터가이스트': 2, '진': 2, '유레이': 2, '모로이': 3, '오니': 1},
  None,
  '목표 플레이어·근접 거리·유령 이벤트·저주 등 정신력 감소 조건을 함께 확인'),
 ('기본 이속',
  '기본 이속이 빠름',
  {'데오겐': 3, '데일드가스트': 3, '타예': 3, '한투': 2, '모로이': 2, '미믹': 1},
  None,
  '일반 이동 속도의 빠른 상태를 관찰. 조건에 따라 느려지는 유령도 다른 특성과 중복될 수 있음'),
 ('기본 이속',
  '기본 이속이 느림',
  {'레버넌트': 3, '아스왕': 2, '한투': 2, '트윈스': 2, '갈루': 2, '오밤보': 2, '타예': 2, '데오겐': 2, '모로이': 1, '다얀': 1},
  None,
  '느린 상태가 나타나는 조건을 확인. 같은 유령이 빠른 특성에도 해당할 수 있음'),
 ('기본 이속',
  '기본 이속이 조건에 따라 변화함',
  {'한투': 4,
   '라이주': 4,
   '모로이': 4,
   '미믹': 3,
   '갈루': 3,
   '오밤보': 3,
   '트윈스': 3,
   '타예': 3,
   '데일드가스트': 3,
   '다얀': 2,
   '데오겐': 2,
   '진': 2},
  None,
  '온도·전자기기·정신력·나이·상태·모방 대상 등 조건 변화와 속도를 함께 기록'),
 ('사냥 중 이속',
  '사냥 중 이속이 빠름',
  {'아스왕': 2,
   '밴시': 2,
   '다얀': 3,
   '데일드가스트': 4,
   '데몬': 2,
   '데오겐': 4,
   '갈루': 3,
   '고료': 2,
   '한투': 3,
   '진': 3,
   '코르모스': 3,
   '메어': 2,
   '모로이': 4,
   '마일링': 2,
   '오바케': 2,
   '오밤보': 3,
   '오니': 2,
   '원령': 2,
   '팬텀': 2,
   '폴터가이스트': 2,
   '라이주': 3,
   '레버넌트': 4,
   '셰이드': 2,
   '스피릿': 2,
   '타예': 3,
   '미믹': 3,
   '트윈스': 3,
   '레이스': 2,
   '요괴': 2,
   '유레이': 2},
  None,
  '일반 시야 가속으로 빨라지는 경우와 고유 능력으로 빠른 경우를 모두 포함. 느린 상태 특성에도 동시에 해당될 수 있음'),
 ('사냥 중 이속',
  '사냥 중 이속이 느림',
  {'레버넌트': 3,
   '데오겐': 4,
   '데일드가스트': 3,
   '타예': 3,
   '다얀': 3,
   '트윈스': 3,
   '갈루': 3,
   '오밤보': 2,
   '한투': 2,
   '모로이': 1,
   '아스왕': 1},
  None,
  '접근 거리·시야·온도·나이·상태 등으로 느려진 구간도 포함'),
 ('사냥 중 이속',
  '사냥 중 이속이 조건에 따라 변화함',
  {'아스왕': 3,
   '밴시': 2,
   '다얀': 4,
   '데일드가스트': 4,
   '데몬': 2,
   '데오겐': 4,
   '갈루': 4,
   '고료': 2,
   '한투': 4,
   '진': 3,
   '코르모스': 3,
   '메어': 2,
   '모로이': 4,
   '마일링': 2,
   '오바케': 2,
   '오밤보': 4,
   '오니': 2,
   '원령': 2,
   '팬텀': 2,
   '폴터가이스트': 2,
   '라이주': 4,
   '레버넌트': 4,
   '셰이드': 2,
   '스피릿': 2,
   '타예': 4,
   '미믹': 4,
   '트윈스': 3,
   '레이스': 2,
   '요괴': 2,
   '유레이': 2},
  None,
  '시야 가속·추격 상태·거리·환경·정신력·나이·상태·능력 조건으로 사냥 중 속도가 달라지는 경우'),
 ('상호작용',
  '물체 상호작용이 잦음',
  {'폴터가이스트': 4, '오니': 2, '밴시': 1, '트윈스': 2, '데일드가스트': 1},
  None,
  '물체 수와 상호작용 기회가 충분했는지 고려'),
 ('상호작용', '물체 상호작용이 적음', {'셰이드': 3, '고료': 2}, None, '플레이어와 같은 방인지, 유령방과 상호작용 기회가 충분했는지 고려'),
 ('플레이어·이동',
  '특정 플레이어 주변으로 이동하는 행동을 함',
  {'레이스': 3, '팬텀': 3, '밴시': 3},
  None,
  '레이스는 순간이동, 팬텀·밴시는 플레이어 쪽으로 이동하는 능력'),
 ('환경·소금', '소금에 특이한 반응을 보임', {'레이스': 4, '갈루': 4}, None, '레이스는 소금을 밟지 않고, 갈루는 소금 접촉 후 상태가 변할 수 있음'),
 ('소리탐지기', '소리탐지기에서 특이한 소리가 들림', {'밴시': 4, '마일링': 2}, None, '밴시의 고유 비명 또는 마일링의 잦은 속삭임을 확인'),
 ('플레이어·사냥', '특정 플레이어만 공격하는 행동을 보임', {'밴시': 5}, None, '목표 플레이어가 실내에 있을 때 다른 플레이어를 무시하는지 관찰'),
 ('플레이어·사냥', '숨어도 유령을 피하기 어려움', {'데오겐': 5}, None, '데오겐은 플레이어 위치를 항상 파악하므로 일반적인 은신처에 숨을 수 없음'),
 ('유령 외형', '유령의 성별 모델이 여성으로만 나타남', {'밴시': 3, '다얀': 3}, None, '제공된 유령 자료의 모델 특성 기준')]

# Hunt movement speeds (m/s), based on Phasmopedia's v0.19.0.2 reference
# and its linked footstep measurements. Standard ghosts have 1.7 m/s base
# and may accelerate with line of sight up to about 2.81 m/s.
SPEED_INFO = {
    "아스왕": ("1.53 m/s", "시야를 확보하면 약 2.52 m/s까지 가속. 기본 속도는 일반 유령보다 느리지만 시야 가속이 빠름."),
    "밴시": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s. 목표 플레이어를 추적."),
    "다얀": ("1.70 m/s", "가까운 플레이어(약 10m 이내)가 정지하면 1.20 m/s, 움직이면 2.25 m/s. 조건에 따라 일반 시야 가속과 다름."),
    "데일드가스트": ("3.00 m/s에서 감소", "서로 다른 물체를 움직일 때마다 약 0.1 m/s씩 느려짐. 시야 가속 없음."),
    "데몬": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "데오겐": ("3.00 → 0.40 m/s", "멀리서는 빠르고 접근할수록 느려짐. 약 2.5m 이내에서 최저 약 0.4 m/s. 시야 가속 없음."),
    "갈루": ("1.36 / 1.70 / 1.96 m/s", "약화 / 평온 / 분노 상태에 따라 속도가 달라짐. 시야 가속은 상태별로 적용."),
    "고료": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "한투": ("약 1.40–2.70 m/s", "지나가는 방의 온도가 낮을수록 빨라짐. 시야 가속 없음."),
    "진": ("1.70 m/s; 조건부 2.50 m/s", "퓨즈 ON, 시야 확보, 플레이어와 3m 이상 떨어져 있으면 2.50 m/s 고정 속도. 3m 이내에서는 특수 가속 해제."),
    "코르모스": ("1.70 m/s; 소리 추적 시 약 2.21 m/s", "시야가 아닌 소리를 따라갈 때 약 1.3배 속도. 시야가 확보된 일반 추적은 기본 시야 가속 적용."),
    "메어": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "모로이": ("약 1.50–3.71 m/s", "평균 정신력이 낮을수록 기본 속도 증가. 시야 가속도 추가 적용."),
    "마일링": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s. 속도보다 발소리 청취 범위가 판별 단서."),
    "오바케": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "오밤보": ("약 1.45 / 1.96 m/s", "평온 / 공격 상태에 따라 속도가 바뀌며 약 2분 주기로 상태 전환. 시야 가속 적용."),
    "오니": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "원령": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "팬텀": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "폴터가이스트": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "라이주": ("1.70 m/s; 전자기기 근처 2.50 m/s", "작동 중인 전자기기 근처에서 2.50 m/s. 멀리 떨어지면 일반 속도와 시야 가속."),
    "레버넌트": ("1.00 m/s; 발견 시 3.00 m/s", "플레이어를 감지하지 못하면 1.00 m/s, 감지하면 마지막으로 감지한 위치까지 3.00 m/s."),
    "셰이드": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "스피릿": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "타예": ("약 2.75 → 1.00 m/s", "젊을 때 빠르고 나이를 먹을수록 약 0.175 m/s씩 감소. 시야 가속 없음."),
    "미믹": ("모방 대상에 따라 변동", "모방 중인 유령의 이동속도와 속도 특성을 복사. 모방 대상이 바뀌면 속도도 달라질 수 있음."),
    "트윈스": ("1.50 또는 1.90 m/s", "느린 쌍둥이와 빠른 쌍둥이 중 하나가 사냥. 각각 일반 시야 가속 적용."),
    "레이스": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "요괴": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
    "유레이": ("1.70 m/s", "일반 시야 가속 적용, 최대 약 2.81 m/s."),
}

# Extra checks that become prominent when their related evidence is found.
EVIDENCE_OBSERVATIONS = {
    "도트": [
        ("카메라에서만 DOTS가 보임", {"고료": 5}, "고료의 핵심 확인법"),
        ("육안으로도 DOTS가 보임", {"고료": -5}, "고료 가능성을 크게 낮춤"),
    ],
    "UV": [
        ("6개 손가락 지문 확인", {"오바케": 5}, "오바케의 특이 지문 형태"),
        ("지문 모양이 평소와 다르게 변함", {"오바케": 4}, "여러 흔적을 비교해 확인"),
    ],
    "오브": [
        ("오브가 보이지만 다른 증거 조합과 맞지 않음", {"미믹": 4}, "미믹의 가짜 오브 가능성"),
    ],
    "주파수": [
        ("스피릿박스 응답 직후 저주로 정신력 급감", {"모로이": 5}, "모로이 저주와 연결"),
        ("가까이서만 스피릿박스 응답", {"데오겐": 4}, "데오겐의 근거리 전용 응답"),
    ],
    "서늘함": [
        ("퓨즈 OFF 사냥 중 입김 확인", {"한투": 4}, "한투의 사냥 중 입김"),
    ],
    "EMF": [
        ("유령이 멀리서 순간이동한 위치에 EMF", {"레이스": 4}, "레이스 순간이동 위치의 EMF 2"),
        ("퓨즈 ON 상태에서 먼 거리 EMF 반응", {"진": 3}, "진의 퓨즈 능력과 연계해 관찰"),
    ],
}

# For reduced-evidence contracts these ghosts have one guaranteed evidence
# when the contract gives one or two evidences.
GUARANTEED = {
    "고료": {"DOTS"},
    "한투": {"빙점 온도"},
    "오바케": {"자외선 (UV)"},
    "모로이": {"영혼 상자"},
    "데오겐": {"영혼 상자"},
}

class App:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_TITLE} v{VERSION}")
        self.root.geometry("270x900")
        self.root.minsize(250, 560)
        self.root.configure(bg="#171a21")
        self.ev_state = {e: 0 for e in EVIDENCE}
        self.ev_count = tk.StringVar(value="3개 (일반)")
        self.trait_vars = {}
        self.trait_checks = {}
        self.category_frames = {}
        self.category_open = {}
        self.selected_ghost = None
        self._popup = None
        self._popup_hide_job = None
        self._style(); self._build(); self.refresh()

    def _style(self):
        s=ttk.Style()
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("TFrame",background="#171a21")
        s.configure("Panel.TFrame",background="#222733")
        s.configure("TLabel",background="#171a21",foreground="#eef2f7",font=("Malgun Gothic",9))
        s.configure("Title.TLabel",font=("Malgun Gothic",13,"bold"),foreground="#ffffff")
        s.configure("Sub.TLabel",foreground="#aeb8c8")
        s.configure("Treeview",background="#202633",fieldbackground="#202633",foreground="#edf2f7",rowheight=25,borderwidth=0)

    def _build(self):
        # Compact evidence panel: no title, legend, count selector, or footer.
        outer=ttk.Panedwindow(self.root,orient="vertical"); outer.pack(fill="both",expand=True,padx=4,pady=4)
        ev_frame=ttk.Frame(outer,style="Panel.TFrame",padding=4); outer.add(ev_frame,weight=0)
        body=ttk.Frame(ev_frame,style="Panel.TFrame"); body.pack(fill="x")
        self.ev_buttons={}
        layout=[("EMF",0,0,"#c74343"),("UV",0,1,"#8b5cf6"),("오브",0,2,"#3b82f6"),("도트",0,3,"#16a34a"),
                ("주파수",1,0,"#0891b2"),("서늘함",1,1,"#0e7490"),("라이팅",1,2,"#a16207")]
        for ev,r,c,color in layout:
            b=tk.Button(body,text=ev,relief="flat",bg=color,fg="white",activebackground="#52627a",
                        font=("Malgun Gothic",9,"bold"),command=lambda x=ev:self.cycle_evidence(x),padx=1,pady=2)
            b.grid(row=r,column=c,sticky="ew",padx=1,pady=1); body.grid_columnconfigure(c,weight=1); self.ev_buttons[ev]=b
        reset_btn=tk.Button(body,text="초기화",relief="flat",bg="#596273",fg="white",activebackground="#718096",
                            font=("Malgun Gothic",9,"bold"),command=self.reset,padx=1,pady=2)
        reset_btn.grid(row=1,column=3,sticky="ew",padx=1,pady=1)

        self.link_frame=ttk.Frame(outer,style="Panel.TFrame",padding=4); outer.add(self.link_frame,weight=1)
        ttk.Label(self.link_frame,text="증거 연계 확인",background="#222733",foreground="#f6d365",font=("Malgun Gothic",10,"bold")).pack(anchor="w",pady=(0,2))
        self.link_body=ttk.Frame(self.link_frame,style="Panel.TFrame"); self.link_body.pack(fill="both",expand=True)

        self.trait_frame=ttk.Frame(outer,style="Panel.TFrame",padding=4); outer.add(self.trait_frame,weight=4)
        ttk.Label(self.trait_frame,text="현장 행동·특성",background="#222733",foreground="#ffffff",font=("Malgun Gothic",10,"bold")).pack(anchor="w",pady=(0,2))
        trait_content=ttk.Frame(self.trait_frame,style="Panel.TFrame"); trait_content.pack(fill="both",expand=True)
        self.trait_canvas=tk.Canvas(trait_content,bg="#222733",highlightthickness=0)
        trait_scroll=ttk.Scrollbar(trait_content,orient="vertical",command=self.trait_canvas.yview)
        self.trait_inner=ttk.Frame(self.trait_canvas,style="Panel.TFrame")
        self.trait_window=self.trait_canvas.create_window((0,0),window=self.trait_inner,anchor="nw")
        self.trait_inner.bind("<Configure>",lambda e:self.trait_canvas.configure(scrollregion=self.trait_canvas.bbox("all")))
        self.trait_canvas.bind("<Configure>",lambda e:self.trait_canvas.itemconfigure(self.trait_window,width=e.width))
        self.trait_canvas.configure(yscrollcommand=trait_scroll.set)
        self.trait_canvas.pack(side="left",fill="both",expand=True); trait_scroll.pack(side="right",fill="y")
        self._bind_wheel(self.trait_canvas,self.trait_canvas); self._bind_wheel(self.trait_inner,self.trait_canvas)

        self.ghost_frame=ttk.Frame(outer,style="Panel.TFrame",padding=4); outer.add(self.ghost_frame,weight=2)
        ttk.Label(self.ghost_frame,text="남은 유령",background="#222733",foreground="#ffffff",font=("Malgun Gothic",10,"bold")).pack(anchor="w",pady=(0,2))
        self.ghost_canvas=tk.Canvas(self.ghost_frame,bg="#222733",highlightthickness=0,height=150)
        ghost_scroll=ttk.Scrollbar(self.ghost_frame,orient="vertical",command=self.ghost_canvas.yview)
        self.ghost_body=ttk.Frame(self.ghost_canvas,style="Panel.TFrame")
        self.ghost_window=self.ghost_canvas.create_window((0,0),window=self.ghost_body,anchor="nw")
        self.ghost_body.bind("<Configure>",lambda e:self.ghost_canvas.configure(scrollregion=self.ghost_canvas.bbox("all")))
        self.ghost_canvas.bind("<Configure>",lambda e:self.ghost_canvas.itemconfigure(self.ghost_window,width=e.width))
        self.ghost_canvas.configure(yscrollcommand=ghost_scroll.set)
        self.ghost_canvas.pack(side="left",fill="both",expand=True); ghost_scroll.pack(side="right",fill="y")
        self._bind_wheel(self.ghost_canvas,self.ghost_canvas); self._bind_wheel(self.ghost_body,self.ghost_canvas)
        self.ghost_buttons={}

    def _bind_wheel(self,w,canvas):
        w.bind("<MouseWheel>",lambda e,c=canvas:(c.yview_scroll(-1*(e.delta//120 or (-1 if e.delta<0 else 1)),"units"),"break"))
        w.bind("<Button-4>",lambda e,c=canvas:(c.yview_scroll(-1,"units"),"break"))
        w.bind("<Button-5>",lambda e,c=canvas:(c.yview_scroll(1,"units"),"break"))

    def evidence_count(self):
        return 3 if self.ev_count.get().startswith("3") else 2 if self.ev_count.get().startswith("2") else 1 if self.ev_count.get().startswith("1") else 0

    def cycle_evidence(self,ev):
        self.ev_state[ev]=(self.ev_state[ev]+1)%3
        self.refresh()

    def _score_candidates(self):
        found={EVIDENCE_KEY[e] for e,v in self.ev_state.items() if v==1}
        ruled={EVIDENCE_KEY[e] for e,v in self.ev_state.items() if v==2}
        n=self.evidence_count(); active=[label for label,v in self.trait_vars.items() if v.get()]
        scores={}
        for name,evidence,ability,strategy in GHOSTS:
            evset=set(evidence); fake=(name=="미믹" and "고스트 오브" in found)
            real_found=found-({"고스트 오브"} if fake else set())
            if n==3:
                if not real_found.issubset(evset): continue
                if evset & ruled and not (name=="미믹" and (evset & ruled)=={"고스트 오브"}): continue
            elif n in (1,2):
                if not real_found.issubset(evset) or (GUARANTEED.get(name,set()) & ruled) or len(real_found)>n: continue
            score=0
            for label in active:
                item=next((x for x in OBSERVATIONS if x[1]==label),None)
                if item: score += item[2].get(name, -1)
                for ev,items in EVIDENCE_OBSERVATIONS.items():
                    for obs,weights,note in items:
                        if obs==label: score += weights.get(name,-1)
            scores[name]=(score,evidence,ability,strategy)
        return scores

    def _render_observations(self,candidate_names):
        for w in self.link_body.winfo_children(): w.destroy()
        self.trait_vars={}; self.trait_checks={}
        found=[e for e,v in self.ev_state.items() if v==1]
        linked=[]
        for ev in found:
            for label,weights,note in EVIDENCE_OBSERVATIONS.get(ev,[]):
                if candidate_names.intersection(weights): linked.append((ev,label,weights,note))
        if not linked:
            ttk.Label(self.link_body,text="",background="#222733",foreground="#9aa7ba",font=("Malgun Gothic",9)).pack(anchor="w")
        for ev,label,weights,note in linked:
            self._add_check(self.link_body,label, f"{ev} 연계 · {note}",weights,highlight=True)
        for child in self.trait_inner.winfo_children(): child.destroy()
        self.category_frames={}
        categories={}
        for cat,label,weights,linked_ev,note in OBSERVATIONS:
            if candidate_names.intersection(weights): categories.setdefault(cat,[]).append((label,weights,note))
        for cat,items in categories.items():
            box=ttk.Frame(self.trait_inner,style="Panel.TFrame"); box.pack(fill="x",pady=(2,4))
            opened=self.category_open.get(cat, True)
            marker="▼" if opened else "▶"
            btn=tk.Button(box,text=f"{marker} {cat}  ({len(items)})",anchor="w",relief="flat",bg="#303949",fg="#ffffff",font=("Malgun Gothic",9,"bold"),command=lambda c=cat:self._toggle_category(c))
            btn.pack(fill="x")
            inner=ttk.Frame(box,style="Panel.TFrame")
            if opened: inner.pack(fill="x",padx=(6,0),pady=1)
            self.category_frames[cat]=(inner,opened,btn)
            for label,weights,note in items: self._add_check(inner,label,note,weights)
        self.trait_inner.update_idletasks(); self.trait_canvas.configure(scrollregion=self.trait_canvas.bbox("all"))

    def _toggle_category(self,cat):
        inner,shown,btn=self.category_frames[cat]
        if shown: inner.pack_forget(); btn.configure(text=btn.cget("text").replace("▼","▶",1))
        else: inner.pack(fill="x",padx=(8,0),pady=2); btn.configure(text=btn.cget("text").replace("▶","▼",1))
        self.category_frames[cat]=(inner,not shown,btn)
        self.category_open[cat]=not shown
        self.trait_inner.update_idletasks(); self.trait_canvas.configure(scrollregion=self.trait_canvas.bbox("all"))

    def _add_check(self,parent,label,note,weights,highlight=False):
        var=self.trait_vars.setdefault(label,tk.BooleanVar(value=False))
        bg="#493f24" if highlight else "#222733"
        cb=tk.Checkbutton(parent,text=label,variable=var,command=self.refresh,anchor="w",justify="left",wraplength=260,bg=bg,fg="#ffe6a3" if highlight else "#e8edf5",selectcolor="#35445a",activebackground=bg,activeforeground="white",font=("Malgun Gothic",9))
        cb.pack(fill="x",anchor="w",pady=0)
        self.trait_checks[label]=cb

    def refresh(self):
        for ev,state in self.ev_state.items():
            txt,bg=(f"✓ {ev}","#245b45") if state==1 else (f"× {ev}","#713c42") if state==2 else (ev,{"EMF":"#c74343","UV":"#8b5cf6","오브":"#3b82f6","도트":"#16a34a","주파수":"#0891b2","서늘함":"#0e7490","라이팅":"#a16207"}[ev])
            self.ev_buttons[ev].configure(text=txt,bg=bg)
        scores=self._score_candidates(); names=set(scores)
        # Rebuild dynamic checklists, retaining checked observations where labels remain available.
        previous={k:v.get() for k,v in self.trait_vars.items()}
        self._render_observations(names)
        for label,value in previous.items():
            if label in self.trait_vars: self.trait_vars[label].set(value)
        # Apply scores after rebuilding controls; evidence-linked checks are also weighted.
        for name in list(scores):
            score=0
            for label,var in self.trait_vars.items():
                if var.get():
                    item=next((x for x in OBSERVATIONS if x[1]==label),None)
                    if item: score+=item[2].get(name,-1)
                    for ev,items in EVIDENCE_OBSERVATIONS.items():
                        for obs,weights,note in items:
                            if obs==label: score+=weights.get(name,-1)
            scores[name]=(score,*scores[name][1:])
        ranked=sorted(scores.items(),key=lambda x:(-x[1][0],x[0]))
        for child in self.ghost_body.winfo_children(): child.destroy()
        self.ghost_buttons={}
        top_score=ranked[0][1][0] if ranked else 0
        for i,(name,(score,evidence,ability,strategy)) in enumerate(ranked):
            if score>=3 and score>=top_score-1: fg="#69e58b"
            elif score>=1: fg="#f3d36b"
            else: fg="#f1f3f6"
            b=tk.Button(self.ghost_body,text=name,relief="flat",bg="#303949",fg=fg,activebackground="#40516a",activeforeground=fg,font=("Malgun Gothic",9,"bold" if score>=3 else "normal"),padx=2,pady=1,command=lambda n=name:self.show_popup(n))
            b.grid(row=i//3,column=i%3,sticky="ew",padx=1,pady=1); self.ghost_body.grid_columnconfigure(i%3,weight=1)
            b.bind("<Enter>",lambda e,n=name:self.show_popup(n)); b.bind("<Leave>",self._schedule_hide_popup)
            self.ghost_buttons[name]=b
        self.ghost_canvas.configure(scrollregion=self.ghost_canvas.bbox("all"))

    def show_popup(self,name):
        self._cancel_hide()
        row=next((g for g in GHOSTS if g[0]==name),None)
        if not row: return
        if self._popup and self._popup.winfo_exists(): self._popup.destroy()
        _,evidence,ability,strategy=row
        speed, speed_note = SPEED_INFO.get(name, ("자료 없음", "속도 정보 확인 필요"))
        self._popup=tk.Toplevel(self.root); self._popup.overrideredirect(True); self._popup.configure(bg="#3c4658")
        x=self.root.winfo_pointerx()+12; y=self.root.winfo_pointery()+8
        self._popup.geometry(f"+{x}+{y}")
        frame=tk.Frame(self._popup,bg="#222733",padx=10,pady=8,highlightthickness=1,highlightbackground="#6d829e"); frame.pack()
        tk.Label(frame,text=name,bg="#222733",fg="#ffffff",font=("Malgun Gothic",11,"bold")).pack(anchor="w")
        tk.Label(frame,text="이동속도: "+speed,bg="#222733",fg="#f6d365",font=("Malgun Gothic",9,"bold")).pack(anchor="w",pady=(4,1))
        tk.Label(frame,text=speed_note,bg="#222733",fg="#cbd5e1",justify="left",wraplength=300,font=("Malgun Gothic",8)).pack(anchor="w",pady=(0,5))
        tk.Label(frame,text=ability+"\\n\\n초반·현장 판별: "+strategy,bg="#222733",fg="#e8edf5",justify="left",wraplength=300,font=("Malgun Gothic",8)).pack(anchor="w")
        tk.Label(frame,text="※ 기본 난이도 기준 참고값. 시야 가속·난이도·날씨 효과에 따라 달라질 수 있음.",bg="#222733",fg="#9aa7ba",justify="left",wraplength=300,font=("Malgun Gothic",7)).pack(anchor="w",pady=(6,0))
        self._popup.bind("<Enter>",lambda e:self._cancel_hide()); self._popup.bind("<Leave>",self._schedule_hide_popup)

    def _schedule_hide_popup(self,event=None):
        self._cancel_hide()
        self._popup_hide_job=self.root.after(250,self._hide_popup)

    def _cancel_hide(self):
        if self._popup_hide_job:
            try:self.root.after_cancel(self._popup_hide_job)
            except tk.TclError:pass
            self._popup_hide_job=None

    def _hide_popup(self):
        self._popup_hide_job=None
        if self._popup and self._popup.winfo_exists(): self._popup.destroy()
        self._popup=None

    def reset(self):
        for e in EVIDENCE:self.ev_state[e]=0
        for v in self.trait_vars.values():v.set(False)
        self.refresh()

def main():
    root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
