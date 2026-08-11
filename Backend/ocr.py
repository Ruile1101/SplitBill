from paddleocr import PaddleOCR


def scan_bill(image_path):
    ocr = PaddleOCR(
        lang="en",
        enable_mkldnn=False
    )

    results = ocr.predict(image_path)

    texts = []

    for result in results:

        rec_texts = result["rec_texts"]
        rec_scores = result["rec_scores"]
        rec_polys = result["rec_polys"]

        for text, score, box in zip(
            rec_texts,
            rec_scores,
            rec_polys
        ):

            if not text.strip():
                continue

            # Convert numpy values to normal Python values
            bbox = [
                [int(point[0]), int(point[1])]
                for point in box
            ]

            texts.append({
                "text": text.strip(),
                "confidence": round(float(score), 3),
                "bbox": bbox
            })

    return texts
