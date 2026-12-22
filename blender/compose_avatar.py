from PIL import Image, ImageDraw, ImageFilter
import math

D = "C:/Users/bencr/AppData/Local/Temp/buffy_avatar/"
rob = Image.open(D + "robot.png").convert("RGBA")
W = 1024

# background: deep purple with a violet + magenta glow behind the bot
bg = Image.new("RGB", (W, W), (14, 10, 28))
px = bg.load()
for y in range(W):
    for x in range(W):
        dx = (x - 512) / 512.0; dy = (y - 470) / 512.0
        r = math.sqrt(dx * dx + dy * dy)
        t = max(0.0, 1.0 - r / 1.05)
        t2 = max(0.0, 1.0 - r / 0.55)
        # base vertical gradient
        base = (18 + int(12 * (1 - y / W)), 12 + int(6 * (1 - y / W)), 34 + int(26 * (1 - y / W)))
        vr = min(255, base[0] + int(150 * t * t))
        vg = min(255, base[1] + int(88 * t * t))
        vb = min(255, base[2] + int(190 * t * t))
        vr = min(255, vr + int(60 * t2 * t2)); vg = min(255, vg + int(20 * t2 * t2)); vb = min(255, vb + int(60 * t2 * t2))
        px[x, y] = (vr, vg, vb)

# soft shadow ellipse under the feet
shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse((250, 838, 774, 900), fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(22))
bg = Image.alpha_composite(bg.convert("RGBA"), shadow)

# fit the robot into the frame
bbox = rob.getbbox()
rob = rob.crop(bbox)
target_h = 800
scale = target_h / rob.height
rob = rob.resize((int(rob.width * scale), target_h), Image.LANCZOS)
rx = (W - rob.width) // 2
ry = 88
bg.alpha_composite(rob, (rx, ry))

# subtle vignette to round it off
vig = Image.new("L", (W, W), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse((-180, -180, W + 180, W + 180), fill=110)
vig = vig.filter(ImageFilter.GaussianBlur(160))
dark = Image.new("RGBA", (W, W), (6, 4, 14, 255))
bg = Image.composite(bg, Image.alpha_composite(bg, dark.point(lambda a: int(a * 0.45))), vig.point(lambda a: 255 - int(a * 1.0)))

out = bg.convert("RGB")
out.save(D + "avatar.png", "PNG")
out.resize((512, 512), Image.LANCZOS).save(D + "avatar_512.png", "PNG")
print("saved", out.size)
