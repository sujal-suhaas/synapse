"""Small grayscale classifiers. No downloaded weights or torchvision dependency."""

from typing import Any


def network(torch: Any, name: str) -> tuple[Any, Any]:
    nn = torch.nn

    def conv(i: int, o: int, k: int = 3, s: int = 1, g: int = 1, act: str = "relu") -> Any:
        layers = [nn.Conv2d(i, o, k, s, k // 2, groups=g, bias=False), nn.BatchNorm2d(o)]
        if act:
            layers.append(nn.Hardswish() if act == "hs" else nn.ReLU())
        return nn.Sequential(*layers)

    class Skip(nn.Module):  # type: ignore[misc, name-defined]
        def __init__(self, body: Any, shortcut: Any, post: Any):
            super().__init__()
            self.body = body
            self.shortcut = shortcut
            self.post = post

        def forward(self, x: Any) -> Any:
            return self.post(self.body(x) + self.shortcut(x))

    class Squeeze(nn.Module):  # type: ignore[misc, name-defined]
        def __init__(self, c: int):
            super().__init__()
            hidden = max(8, round(c / 32) * 8)
            self.scale = nn.Sequential(
                nn.AdaptiveAvgPool2d(1),
                nn.Conv2d(c, hidden, 1),
                nn.ReLU(),
                nn.Conv2d(hidden, c, 1),
                nn.Hardsigmoid(),
            )

        def forward(self, x: Any) -> Any:
            return x * self.scale(x)

    layers: list[Any] = []
    if name == "tiny":
        layers = [conv(1, 8, 5, 2), conv(8, 16, 3, 2), conv(16, 24, 3, 2)]
        channels = 24
    elif name == "residual":
        layers = [conv(1, 64, 7, 2), nn.MaxPool2d(3, 2, 1)]
        channels = 64
        for width in (64, 128, 256, 512):
            for _ in range(2):
                stride = 1 if channels == width else 2
                body = nn.Sequential(conv(channels, width, s=stride), conv(width, width, act=""))
                shortcut = (
                    nn.Identity() if stride == 1 else conv(channels, width, 1, stride, act="")
                )
                layers.append(Skip(body, shortcut, nn.ReLU()))
                channels = width
    elif name == "mobile":
        layers = [conv(1, 16, 3, 2, act="hs")]
        channels = 16
        for k, expansion, out, stride, se, act in (
            (3, 16, 16, 2, True, "relu"),
            (3, 72, 24, 2, False, "relu"),
            (3, 88, 24, 1, False, "relu"),
            (5, 96, 40, 2, True, "hs"),
            (5, 240, 40, 1, True, "hs"),
            (5, 240, 40, 1, True, "hs"),
            (5, 120, 48, 1, True, "hs"),
            (5, 144, 48, 1, True, "hs"),
            (5, 288, 96, 2, True, "hs"),
            (5, 576, 96, 1, True, "hs"),
            (5, 576, 96, 1, True, "hs"),
        ):
            block = []
            if expansion != channels:
                block.append(conv(channels, expansion, 1, act=act))
            block.append(conv(expansion, expansion, k, stride, expansion, act))
            if se:
                block.append(Squeeze(expansion))
            block.append(conv(expansion, out, 1, act=""))
            unit = nn.Sequential(*block)
            layers.append(
                Skip(unit, nn.Identity(), nn.Identity())
                if stride == 1 and channels == out
                else unit
            )
            channels = out
        layers.append(conv(channels, 576, 1, act="hs"))
        channels = 576
    else:
        raise ValueError("unknown encoder")
    return nn.Sequential(*layers, nn.AdaptiveAvgPool2d((1, 2)), nn.Flatten()), nn.Linear(
        channels * 2, 2
    )
