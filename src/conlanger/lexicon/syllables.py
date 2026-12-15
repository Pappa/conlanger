from __future__ import annotations

import re

import numpy as np
from pydantic import Field, model_validator

from conlanger.lexicon.phonology import SYLLABLE_STRUCTURE
from conlanger.utils.models import StrictModel

ALL_STRUCTURES = np.array(SYLLABLE_STRUCTURE)


class SyllableStructures:
    def __init__(self, seed=None) -> None:
        np.random.seed(seed)
        self._languages = ALL_STRUCTURES[:, 0]
        self._structures = ALL_STRUCTURES[:, 1]
        self._unique_structures, counts = np.unique(
            self._structures,
            return_counts=True,
        )
        self._probabilities = counts / counts.sum()

    def pick(self, weirdness=0.5):
        x = min(1, max(0, weirdness))
        prob = self._probabilities.copy()
        prob[np.random.rand(*prob.shape) < x] += x
        prob /= prob.sum()
        return np.random.choice(self._unique_structures, p=prob)


class SyllableToken(StrictModel):
    type: str
    optional: bool = False
    valid_types: str = "CVGN"

    @model_validator(mode="after")
    def check_type_in_valid_types(self) -> SyllableToken:
        if self.type not in self.valid_types:
            msg = f"Invalid type: {self.type}"
            raise ValueError(msg)
        return self

    def __str__(self) -> str:
        return f"({self.type})" if self.optional else self.type


class SyllableStructure(StrictModel):
    structure: str
    tokens: list[SyllableToken] = Field(default_factory=list, repr=False)

    @model_validator(mode="after")
    def build_tokens(self) -> SyllableStructure:
        self.tokens = self._parse_structure(self.structure)
        return self

    def _parse_structure(self, structure: str) -> list[SyllableToken]:
        types = "".join(sorted([x for x in structure if x.isalpha()]))
        matches = re.findall(rf"\([{types}]\)|[{types}]", structure)

        if len(matches) == 0 or "".join(matches) != structure:
            raise ValueError("Invalid syllable structure")

        return [
            SyllableToken(
                type=re.search(rf"[{types}]", c).group(0),  # type: ignore[union-attr]
                optional=len(c) > 1,
            )
            for c in matches
        ]

    def __iter__(self):
        yield from self.tokens

    def __len__(self):
        return len(self.tokens)

    def __str__(self):
        return "".join([str(t) for t in self.tokens])
