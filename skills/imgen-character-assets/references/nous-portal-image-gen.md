# Image generation through Nous Portal (nano-banana-3 and siblings)

Use when the user wants a job paid from Nous Portal credit instead of imgen/OG, or when imgen has no
image model. Nous Portal is OpenAI-compatible at `https://inference-api.nousresearch.com/v1`.

## Call shape

- Endpoint: `POST /chat/completions` with `"modalities": ["image", "text"]`.
- Models: `google/gemini-nano-banana-3` (default, best identity match from a reference),
  `google/gemini-3-pro-image` (fallback), `google/gemini-nano-banana-2.1`.
- 참조는 텍스트 뒤 같은 메시지에 `{"type":"image_url","image_url":{"url":"data:<mime>;base64,..."}}`로 넣습니다. `with Image.open(path) as im:` 안에서 `im.load()` 후 `im.format`과 `im.size`를 확인합니다. 응답 바이트는 요청한 파일명과 달리 JPEG일 수 있습니다. 러너가 참조 확장자로 MIME을 정하므로 JPEG 원본은 `.jpg` 사본을 사용하고 엔진에 PNG가 필요하면 실제로 PNG로 다시 저장합니다.
- Result: `choices[0].message.images[0].image_url.url` is a `data:` URL; base64-decode the part after the
  comma. `usage.cost` is the USD price of that call, so log it per image (`cost.log`) and sum it for the report.
- Measured: about $0.04 and 8-12 s per 864x1152 image.

## Running many in parallel

1. 시작 전에 이번 작업의 장수와 비용 상한을 정하고, 당일 이미 쓴 금액을 확인합니다. 재시도와 여분도 상한에 포함합니다.
2. 새 출력 경로로 `jobs.json`에 `{out, prompt, refs, model}` 목록을 만듭니다. 상대 경로는 JSON 파일 기준입니다. 중복·기존 출력 경로와 참조 파일을 먼저 확인한 후 `python3 scripts/nous_image_batch.py jobs.json 2`처럼 실행합니다. 한 장씩 정산해야 하면 작업 목록 자체를 한 장씩 나눕니다. `workers=1`만으로는 잔액에 따라 중단되지 않습니다.
3. 종료 코드 외에 각 항목의 `OK/NOIMG/ERR`, 실제 파일 디코딩, `<out dir>/cost.log`를 대조합니다. 성공분은 `Decimal(line.rsplit('\t', 1)[1])`로 합산하고, 장부에 공급자·작업 경로·호출별 금액을 남깁니다. 같은 로그를 다시 읽을 때는 원본 경로와 행 번호로 중복 집계를 피합니다. 같은 파일명의 재시도는 별도 청구일 수 있습니다.
4. 응답이 없거나 비용이 누락된 항목을 무료로 간주하지 않습니다. 제공자 사용 내역과 대조한 뒤 예약을 정산하고, 부분 성공 시 전체 목록을 재실행하지 않습니다. 공급자가 바뀌어도 일일 누적액은 유지합니다. 확인한 작업 합계와 전체 당일 사용액을 구분하고, 로컬 장부를 공급자가 강제하는 결제 한도로 설명하지 않습니다.

## Refusals

- `NOIMG`는 결과 상태이지 원인이 아닙니다. `finish_reason`과 `native_finish_reason`을 확인합니다. `content_filter` 또는 `PROHIBITED_CONTENT`가 나오면 필터 사유를 저작권이나 잔액 소진으로 단정하지 말고 해당 요청을 중단합니다. 필터를 피하려고 공급자나 표현을 바꾸지 않습니다. 네트워크 오류·속도 제한도 크레딧 소진의 증거가 아닙니다.

## Checking a set

Build one comparison sheet: top row the reference (profile picture or mascot art), bottom row the
sprite, a label under each. Run vision on that one image and ask, per column, whether the sprite reads
as the same avatar, whether the style matches the rest, and whether the background is flat. Attach that
sheet as the report's single MEDIA line.
