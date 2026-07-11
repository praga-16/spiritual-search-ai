from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


class Transliterator:

    def __init__(self):

        self.tokenizer = AutoTokenizer.from_pretrained(
            "ai4bharat/indictrans2-en-indic-1B"
        )

        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            "ai4bharat/indictrans2-en-indic-1B"
        )

    def tanglish_to_tamil(self, text):

        inputs = self.tokenizer(
            text,
            return_tensors="pt"
        )

        outputs = self.model.generate(**inputs)

        return self.tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )
    