# 다음 영상 스토리 3개 (복붙용 프롬프트)

공통 규칙: `skills/mascot-dance-reel/SKILL.md` + `references/music-and-sfx.md`.
1080x1920, 60fps, 20~24초. 자막은 시작 한 줄과 끝 "…0명" 한 줄만 쓰고, 상단 띠(y 210~340)에 넣는다. 음악은 150 BPM 장조 루프를 쓴다. 셋업은 반박자 느낌으로 멀게 깔고, 스톱 비트 한 번 뒤에 드롭한다.
주인공은 무지개 모히칸 유령(입 없음)이다. 표정은 `projects/ghost-expressions/expr.py`의 키(눈 ^^, 눈물 고임, 떨어지는 눈물, 홍조, /// 사선, 땀방울, 손 가림, 엿보기, 볏 처짐, 반짝이)로만 만든다.
조연은 `media/ghost-cast-lineup_1.png`에 있다: 구름 양 · 민트 젤리 문어 · 별사탕 병아리 · 두부 큐브 고양이.

---

## 1. 단체사진 「눈 뜬 사람 0명」 — 부끄러움 → 웃음

**한 줄**: 사진 찍자는 말에 부끄러워 숨던 유령이 셔터 순간 웃어 버리고, 결과 사진에는 모두 ^^ 눈이다.

**세트·소품**: 파스텔 포토부스와 커다란 폴라로이드 카메라(주인공 소품). 카메라 LCD에 "3 · 2 · 1" 숫자가 뜬다. 사진 한 장이 네 컷 스트립으로, 다시 벽 가득한 사진으로 불어난다.

**비트 시트**
- 0.0~3.2s (반박자, 오르골, IV–V–iii–vi): 자막 「단체사진 한 장만 찍자!」. 클로즈업에서 홍조가 차오르고 /// 사선이 뜬다. 두 손으로 눈을 가린다.
- 3.2~4.4s: LCD "3·2…"에 손가락 사이로 엿본다. 땀방울이 또르륵 흐른다. 볏이 처진다.
- 4.4~4.8s (스톱 비트, 무음): 플래시가 하얗게 터진다.
- 4.8s 드롭 (V→I): 눈이 ^^로 바뀌고 키득거리며 떤다. 반짝이가 뜨고 혼자 춤춘다.
- 8~13s: 구름 양과 병아리가 포토부스에 뿅 하고 들어온다. 비트마다 플래시가 터지고 포즈가 바뀐다(하트 손, 볼 감싸기, 만세).
- 13~17s: 젤리 문어가 촉수 여섯 개로 V를 한다. 두부 고양이까지 모여 다섯이 된다. 인화된 스트립이 줄줄 나온다.
- 17~22s: 자막 「눈 뜬 사람 0명」. 벽 가득한 사진 속 모두가 ^^ 눈이고, 그 앞에서 단체로 춤춘다.

**효과음**: 홍조 '뿅' 상승음, 사선 '띠링'×2, 손 가림 '폭', LCD 삑삑 카운트(박자 위), 플래시 '찰칵+펑'(드롭 직전), 키득 처프 6개, 인화 '지이잉'(16분음), 끝 자막에서 '땡' 스팅어.

**키프레임 이미지 프롬프트 (imgen `--ref rainbow-ghost-turnaround_1.png`, 1024x1536)**
```
Cute chubby cream-white ghost mascot with a rainbow mohawk crest, black bead eyes, NO mouth, deep pink blush with tiny diagonal blush lines, both stubby hands covering its eyes and peeking between them, standing in a pastel photo booth with a giant cute polaroid camera whose screen shows "3", soft matte vinyl blind-box toy 3D render, soft studio lighting, bright pastel lavender and peach, vertical 9:16 composition with empty space at the top, no text
```

---

## 2. 알람 「5분만 잔 사람 0명」 — 졸림 → 눈물 → 웃음

**한 줄**: 아침 알람에 "5분만…"을 외친 유령이 다시 눈을 뜨니 오후 2시다. 친구들도 다 자고 있다.

**세트·소품**: 아침 햇살이 드는 침실, 별무늬 이불, 탁상 알람시계(주인공 소품, 화면에 숫자). 구름 양은 베개 역할이다. 취침용 고깔모자를 쓴 sleepy 변형을 쓴다(`ghost-distill-sleepy_1.png`).

**비트 시트**
- 0.0~3.2s (반박자, 먹먹한 셀레스타): 자막 「알람 딱 5분만…」. 알람이 07:00에서 울린다. 눈을 반쯤 감은 채 손을 뻗어 끈다. 볏이 납작하다.
- 3.2~5.0s: 시계 숫자가 07:05 → 07:30 → 09:00으로 빙글 돌고, 창밖 해가 위로 쭉 올라간다.
- 5.0~5.6s (스톱 비트): 14:00에서 눈이 번쩍 커진다. 땀방울이 흐른다.
- 5.6~7.0s: 눈물이 고였다가 볼을 타고 똑똑 떨어진다(오르골 vi 화음). 하강 슬라이드 휘슬.
- 7.0s 드롭: 이불이 들썩이더니 양·병아리·문어·고양이가 모두 잠옷 차림으로 튀어나온다. 다들 늦잠이었다. 서로 보고 ^^로 웃어 버린다.
- 10~17s: 침대 위 트램펄린 댄스. 비트마다 베개가 튀어 오른다. 알람시계가 다섯 개로 늘어 박자에 맞춰 울린다.
- 17~22s: 자막 「5분만 잔 사람 0명」. 해 지는 창 앞에서 단체로 춤춘다.

**효과음**: 알람 '띠리리'(I 화음 아르페지오), 끄기 '탁', 시계 빨리감기 틱틱(16분음 상승), 눈 번쩍 '띠용', 눈물 '똑 똑'(8분음), 이불 '부스럭+퐁', 알람 다섯 개는 박자 위에 화음으로 쌓는다.

**키프레임 이미지 프롬프트**
```
Cute chubby cream-white ghost mascot with a flattened rainbow mohawk crest and a pastel blue nightcap, black bead eyes wide open in shock with glossy tear drops welling up and rolling down its cheeks, NO mouth, pink blush, sitting up in a cozy bed with a starry blanket, a cute round alarm clock on the nightstand showing 14:00, warm afternoon sunlight through the window, a fluffy cloud lamb as the pillow, soft matte vinyl blind-box toy 3D render, bright pastel colors, vertical 9:16 with empty space at the top, no text
```

---

## 3. 노래방 「한 곡만 부른 사람 0명」 — 수줍음 → 아이돌 폭주

**한 줄**: "나 노래 못해…" 하며 마이크를 피하던 유령이 반주가 터지자 아이돌 변형으로 바뀌어 끝까지 마이크를 안 놓는다.

**세트·소품**: 네온 파스텔 노래방 룸, 큰 노래방 모니터(점수 화면 "100점!"), 핑크 마이크, 탬버린, 하트 응원봉. 아이돌 변형을 쓴다(`ghost-distill-idol_1.png`, 별 스티커와 높은 볏).

**비트 시트**
- 0.0~3.2s (반박자, 오르골): 자막 「나 노래 진짜 못해…」. 친구들이 마이크를 내민다. 홍조와 /// 사선, 두 손으로 볼을 감싸고 고개를 숙인다.
- 3.2~4.4s: 마이크를 받아 들고 떤다. 땀방울. 모니터에 곡 제목 대신 ♪ 아이콘이 뜬다.
- 4.4~4.8s (스톱 비트): 룸 조명이 꺼지고 눈만 반짝인다.
- 4.8s 드롭: 미러볼이 켜지면서 아이돌 변형으로 뿅 바뀐다(별 스티커, 볏이 길게 자란다). ^^ 윙크, 반짝이.
- 8~13s: 젤리 문어가 촉수 여섯 개로 탬버린 여섯 개를 친다(16분음). 병아리는 응원봉을 흔든다.
- 13~16s: 모니터 "100점!"에 다 같이 만세한다. 주인공은 감동해 ^^ 눈으로 기쁨의 눈물을 흘린다.
- 16~22s: 모니터 대기열이 "다음 곡 ▶ 다음 곡 ▶ 다음 곡"으로 쭉 늘어난다. 자막 「한 곡만 부른 사람 0명」. 마이크를 안 놓고 단체로 춤춘다.

**효과음**: 홍조 '뿅', 마이크 하울링 '삐-'(짧게, 웃기게), 조명 꺼짐 '툭', 변신 '샤라랑' 글로켄 글리산도, 탬버린(박자 위), 점수 팡파르(I 화음 브라스 스탭), 대기열 추가 '띵 띵 띵'(8분음 상승).

**키프레임 이미지 프롬프트**
```
Cute chubby cream-white ghost mascot with an extra tall glossy rainbow mohawk crest, sparkly star stickers on its cheeks, black bead eyes closed in a happy ^^ arc with joyful tear drops, NO mouth, pink blush, holding a tiny pink microphone, in a neon pastel karaoke room with a big screen showing a score of 100, a mint jelly octopus playing six tambourines and a yellow star-candy chick waving a heart light stick behind, disco ball sparkles, soft matte vinyl blind-box toy 3D render, vertical 9:16 with empty space at the top, no text
```

---

## 추가할 조연 캐릭터 (모델링 순서)

1. **구름 양**: 구름 덩어리를 겹친 몸, 라일락 발굽과 말린 뿔. 베개나 쿠션 역할을 하고, 점프하면 구름이 퐁퐁 흩어진다.
2. **민트 젤리 문어**: 반투명 글로시 재질(Blender Principled transmission 0.6), 짧은 촉수 6개. 6개 동시 동작(탬버린, V 사인, 박수)이 개그 포인트다.
3. **별사탕 병아리**: 노란 몸에 머리 위 별사탕 3개. 응원봉이나 깃발을 맡는 치어리더다.
4. **두부 큐브 고양이**: 둥근 모서리 정육면체 몸에 삼각 귀. 박자에 맞춰 찌그러졌다 펴지는 스쿼시가 크게 들어가서 춤이 웃기다.

모두 입 없이 구슬 눈과 홍조로 표현하고, 표정 키는 유령과 같은 `expression(t)`를 공유한다.
