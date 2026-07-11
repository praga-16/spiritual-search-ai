from dataclasses import dataclass, field


@dataclass
class Article:

    refid: int

    cn_id: int

    cn_title: str

    deeplink: str

    lang: str

    title: str = ""

    image: str = ""

    subtitle: list = field(default_factory=list)

    paragraphs: list = field(default_factory=list)

    bullets: list = field(default_factory=list)

    captions: list = field(default_factory=list)

    hints: list = field(default_factory=list)

    search_text: str = ""