from dataclasses import dataclass, field


@dataclass(frozen=True)
class Section:
    label: str  # "Slide 3" / "Page 3"
    text: str


@dataclass(frozen=True)
class Chunk:
    index: int
    content: str
    metadata: dict = field(default_factory=dict)
