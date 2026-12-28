# Arden Dungeon - paket 2. Harus jalan SETELAH arden_paket_besar.py.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"

def write(rel, pkg, imports, body):
    head = f"package {P}.{pkg};\n\n" + "".join(f"import {i.replace('@', P)};\n" for i in imports)
    (SRC / rel).write_text(head + "\n" + body.lstrip("\n"), encoding="utf-8")

def edit(path, anchor, new, marker):
    t = path.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {path.name}: {anchor}"
    path.write_text(t.replace(anchor, new, 1), encoding="utf-8")

def add_props(name, data):
    f = Path("core/src/main/assets/messages") / name
    old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
    f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")

# 1. Pengikut dilemahkan dan perlahan rapuh
write("actors/mobs/npcs/Pengikut.java", "actors.mobs.npcs",
      ["@.Dungeon", "@.actors.Char", "@.sprites.SkeletonSprite", "com.watabou.utils.Bundle", "com.watabou.utils.Random"], """
public class Pengikut extends DirectableAlly {

	private int power = 0;
	private int decay = 5;

	{
		spriteClass = SkeletonSprite.class;
		HP = HT = 12;
		defenseSkill = 4;
	}

	public void setup(int level) {
		power = level;
		HP = HT = 12 + Dungeon.depth + level*5;
		defenseSkill = 4 + Dungeon.depth/3;
	}

	@Override
	protected boolean act() {
		if (--decay <= 0) {
			decay = 5;
			damage(1, this);
			if (!isAlive()) return true;
		}
		return super.act();
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange(1 + power, 4 + Dungeon.depth/3 + power*2);
	}

	@Override
	public int attackSkill(Char target) {
		return 8 + Dungeon.depth/2 + power;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange(0, power);
	}

	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		bundle.put("power", power);
		bundle.put("decay", decay);
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		power = bundle.getInt("power");
		decay = bundle.getInt("decay");
	}
}
""")

# 2. Tongkat bisa di-upgrade
f = SRC / "items/TongkatTulang.java"
edit(f, "unique = true;", "unique = true;\n\t\tlevelKnown = true;", "levelKnown = true;")
edit(f, "int cost = Math.max(1, hero.HT/5);", "int cost = Math.max(1, hero.HT/4);", "hero.HT/4")
edit(f, "count >= 2 ||", "count >= (buffedLvl() >= 3 ? 2 : 1) ||", "buffedLvl() >= 3")
edit(f, "GameScene.add(ally);", "ally.setup(buffedLvl());\n\t\t\t\tGameScene.add(ally);", "ally.setup")
edit(f, "public boolean isUpgradable() {\n\t\treturn false;", "public boolean isUpgradable() {\n\t\treturn true;", "public boolean isUpgradable() {\n\t\treturn true;")

# 3-10. Delapan buah berefek
def food(cls, image, imports, effect, title, desc):
    write(f"items/food/{cls}.java", "items.food",
          ["@.actors.hero.Hero", "@.sprites.ItemSpriteSheet"] + imports, f"""
public class {cls} extends Food {{

	{{
		image = ItemSpriteSheet.{image};
		energy = 30f;
	}}

	@Override
	protected void satisfy(Hero hero) {{
		super.satisfy(hero);
		{effect}
	}}
}}
""")
    k = f"items.food.{cls.lower()}"
    add_props("items/items.properties", {f"{k}.name": title, f"{k}.desc": desc})

B = "@.actors.buffs."
prolong = lambda n: ([B + "Buff", B + n], f"Buff.prolong(hero, {n}.class, {n}.DURATION);")
FOODS = [
    ("BuahKilat", "PASTY", *prolong("Haste"), "Buah Kilat", "Bergerak lebih cepat sementara."),
    ("BuahBayang", "RATION", *prolong("Invisibility"), "Buah Bayang", "Tak terlihat sementara."),
    ("BuahSayap", "MEAT", *prolong("Levitation"), "Buah Sayap", "Melayang sementara."),
    ("BuahMata", "STEAK", *prolong("MindVision"), "Buah Mata", "Melihat posisi musuh sementara."),
    ("BuahBatu", "RATION", [B + "Barkskin"], "Barkskin.conditionallyAppend(hero, 2 + hero.lvl/2, 3);", "Buah Batu", "Kulit mengeras."),
    ("BuahApi", "STEAK", [B + "Buff", B + "FireImbue"], "Buff.affect(hero, FireImbue.class).set(FireImbue.DURATION);", "Buah Api", "Seranganmu berapi."),
    ("BuahPerisai", "PASTY", [B + "Buff", B + "Barrier"], "Buff.affect(hero, Barrier.class).setShield(10 + hero.HT/4);", "Buah Perisai", "Memberi perisai."),
    ("BuahPenawar", "MEAT", [B + n for n in ("Buff", "Poison", "Bleeding", "Blindness", "Cripple")],
     "Buff.detach(hero, Poison.class);\n\t\tBuff.detach(hero, Bleeding.class);\n\t\tBuff.detach(hero, Blindness.class);\n\t\tBuff.detach(hero, Cripple.class);",
     "Buah Penawar", "Menyembuhkan racun, luka, buta, dan pincang."),
]
for row in FOODS:
    food(*row)

# 11. Gulungan Petir
write("items/GulunganPetir.java", "items",
      ["@.Assets", "@.Dungeon", "@.actors.Char", "@.actors.hero.Hero", "@.actors.mobs.Mob",
       "@.sprites.ItemSpriteSheet", "com.watabou.noosa.audio.Sample", "java.util.ArrayList"], """
public class GulunganPetir extends Item {

	private static final String AC_ZAP = "ZAP";

	{
		image = ItemSpriteSheet.MAGIC_INFUSE;
		defaultAction = AC_ZAP;
		stackable = true;
	}

	@Override
	public ArrayList<String> actions(Hero hero) {
		ArrayList<String> actions = super.actions(hero);
		actions.add(AC_ZAP);
		return actions;
	}

	@Override
	public void execute(Hero hero, String action) {
		super.execute(hero, action);
		if (!action.equals(AC_ZAP)) return;

		detach(hero.belongings.backpack);
		Sample.INSTANCE.play(Assets.Sounds.LIGHTNING);
		for (Mob m : Dungeon.level.mobs.toArray(new Mob[0])) {
			if (m.alignment == Char.Alignment.ENEMY && Dungeon.level.heroFOV[m.pos]) {
				m.sprite.flash();
				m.damage(8 + Dungeon.depth*2, this);
			}
		}
		hero.sprite.operate(hero.pos);
		hero.busy();
		hero.spend(1f);
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	@Override
	public int value() {
		return 30 * quantity;
	}
}
""")
add_props("items/items.properties", {
    "items.gulunganpetir.name": "Gulungan Petir",
    "items.gulunganpetir.ac_zap": "SAMBAR",
    "items.gulunganpetir.desc": "Menyambar semua musuh yang terlihat.",
    "items.tongkattulang.desc": "Memanggil kerangka yang perlahan rapuh. Bisa di-upgrade; mulai +3 bisa 2 kerangka. Memakai 1/4 HP maksimum.",
})

# 12. Lebih banyak jenis musuh elit
level = SRC / "levels/Level.java"
edit(level, "} else if (roll < 9) {", """} else if (roll == 9) {
				Buff.affect(m, ChampionEnemy.AntiMagic.class);
			} else if (roll == 10) {
				Buff.affect(m, ChampionEnemy.Blessed.class);
			} else if (roll < 9) {""", "ChampionEnemy.AntiMagic")

# item baru muncul di lantai
food_line = "addItemToSpawn(Generator.random(Generator.Category.FOOD));"
cases = "".join(f"\n\t\t\t\t\tcase {i}: addItemToSpawn(new {P}.items.food.{row[0]}()); break;" for i, row in enumerate(FOODS))
edit(level, food_line, food_line + f"""
			for (int n = 0; n < 2; n++) {{
				switch (Random.Int(12)) {{{cases}
					case 8: addItemToSpawn(new {P}.items.GulunganPetir()); break;
					default: break;
				}}
			}}""", "items.GulunganPetir")

# modal tes
edit(SRC / "actors/hero/HeroClass.java", "waterskin.collect();",
     f"waterskin.collect();\n\t\tnew {P}.items.GulunganPetir().quantity(2).collect();\n\t\tnew {P}.items.food.BuahKilat().collect();", "GulunganPetir")

# 13. Log crash: ditampilkan saat game dibuka lagi
launcher = Path("android/src/main/java/com/shatteredpixel/shatteredpixeldungeon/android/AndroidLauncher.java")
edit(launcher, "super.onCreate(savedInstanceState);", """super.onCreate(savedInstanceState);

		final java.io.File crashFile = new java.io.File(getFilesDir(), "arden_crash.txt");
		final Thread.UncaughtExceptionHandler oldHandler = Thread.getDefaultUncaughtExceptionHandler();
		Thread.setDefaultUncaughtExceptionHandler((crashThread, crash) -> {
			try (java.io.PrintWriter out = new java.io.PrintWriter(crashFile)) {
				crash.printStackTrace(out);
			} catch (Exception ignored) {
			}
			if (oldHandler != null) oldHandler.uncaughtException(crashThread, crash);
		});
		if (crashFile.exists()) {
			try {
				java.io.BufferedReader in = new java.io.BufferedReader(new java.io.FileReader(crashFile));
				StringBuilder text = new StringBuilder();
				String line;
				while ((line = in.readLine()) != null && text.length() < 4000) text.append(line).append('\\n');
				in.close();
				final String report = text.toString();
				new android.app.AlertDialog.Builder(this)
						.setTitle("Log crash terakhir")
						.setMessage(report)
						.setPositiveButton("Salin", (dialog, which) -> ((android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE))
								.setPrimaryClip(android.content.ClipData.newPlainText("crash", report)))
						.setNegativeButton("Tutup", null)
						.show();
			} catch (Exception ignored) {
			}
			crashFile.delete();
		}""", "arden_crash.txt")
print("Paket 2 terpasang")
