# Arden Dungeon - gabungan semua setelah paket 3b (paket 4-10, Menara Sihir, Portal Dimensi).

exec(compile(r'''
# Arden Dungeon - paket 4 sampai 10. Butuh paket besar, 2, 3, dan 3b.
# Arden Dungeon - paket 4: subclass Necromancer untuk Mage. Jalan setelah paket 3b.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"

def edit(path, anchor, new, marker):
    t = path.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {path.name}: {anchor}"
    path.write_text(t.replace(anchor, new, 1), encoding="utf-8")

edit(SRC / "actors/hero/HeroSubClass.java", "WARLOCK(HeroIcon.WARLOCK),",
     "WARLOCK(HeroIcon.WARLOCK),\n\tNECROMANCER(HeroIcon.WARLOCK),", "NECROMANCER(")

edit(SRC / "actors/hero/HeroClass.java",
     "MAGE( HeroSubClass.BATTLEMAGE, HeroSubClass.WARLOCK ),",
     "MAGE( HeroSubClass.BATTLEMAGE, HeroSubClass.WARLOCK, HeroSubClass.NECROMANCER ),",
     "HeroSubClass.NECROMANCER")

# talent tier 3 sementara meminjam milik Battlemage
edit(SRC / "actors/hero/Talent.java", "case BATTLEMAGE:\n\t\t\t\tCollections.addAll(tierTalents, EMPOWERED_STRIKE",
     "case BATTLEMAGE: case NECROMANCER:\n\t\t\t\tCollections.addAll(tierTalents, EMPOWERED_STRIKE", "case NECROMANCER:")

# musuh yang mati bisa bangkit jadi kerangka
edit(SRC / "actors/mobs/Mob.java", "rollToDropLoot();\n", f"""rollToDropLoot();

			if (Dungeon.hero.subClass == {P}.actors.hero.HeroSubClass.NECROMANCER
					&& cause != Chasm.class && Random.Int(4) == 0) {{
				int raised = 0;
				for (Mob other : Dungeon.level.mobs.toArray(new Mob[0])) {{
					if (other instanceof {P}.actors.mobs.npcs.Pengikut) raised++;
				}}
				if (raised < 3) {{
					for (int n : com.watabou.utils.PathFinder.NEIGHBOURS8) {{
						int cell = pos + n;
						if (Dungeon.level.passable[cell] && {P}.actors.Actor.findChar(cell) == null) {{
							{P}.actors.mobs.npcs.Pengikut ally = new {P}.actors.mobs.npcs.Pengikut();
							ally.pos = cell;
							ally.setup(Dungeon.hero.lvl/6);
							{P}.scenes.GameScene.add(ally);
							{P}.utils.GLog.p("Arwah bangkit menjadi pengikutmu!");
							break;
						}}
					}}
				}}
			}}
""", "Arwah bangkit")

# topeng Tengu di menu cheat, untuk tes
book = SRC / "items/BukuCheat.java"
edit(book, '"Emas +1000", "< Kembali") {', '"Emas +1000", "Beri Topeng Tengu", "< Kembali") {', "Beri Topeng Tengu")
edit(book, "if (index < 5) character(hero);", "if (index == 5) give(hero, TengusMask.class);\n\t\t\t\tif (index < 6) character(hero);", "give(hero, TengusMask.class)")
edit(book, '"Paket 3b: spawn musuh', '"Paket 4: subclass Necromancer (Mage).\\n\\n"\n\t\t\t\t+ "Paket 3b: spawn musuh', "Paket 4:")

f = Path("core/src/main/assets/messages/actors/actors.properties")
data = {
    "actors.hero.herosubclass.necromancer": "necromancer",
    "actors.hero.herosubclass.necromancer_short_desc": "_Necromancer_ bisa membangkitkan musuh yang mati menjadi kerangka.",
    "actors.hero.herosubclass.necromancer_desc": "Musuh yang mati berpeluang 25% bangkit menjadi kerangka pengikut, maksimal 3. Kerangka perlahan rapuh.",
}
old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")
print("Paket 4 terpasang")

from pathlib import Path
SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"
MSG = Path("core/src/main/assets/messages")

def edit(rel, anchor, new, marker):
    f = SRC / rel
    t = f.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {rel}: {anchor}"
    f.write_text(t.replace(anchor, new, 1), encoding="utf-8")

def java(rel, text):
    (SRC / rel).write_text(text.replace("$P", P), encoding="utf-8")

def props(name, data):
    f = MSG / name
    old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
    f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")

# 5. tombol cheat di bawah menu garis tiga
edit("items/BukuCheat.java", "\tprivate void mainMenu(Hero hero) {",
     "\tpublic static void open() {\n\t\tnew BukuCheat().mainMenu(Dungeon.hero);\n\t}\n\n\tprivate void mainMenu(Hero hero) {",
     "public static void open()")
edit("ui/MenuPane.java", "private MenuButton btnMenu;",
     f"private MenuButton btnMenu;\n\tprivate {P}.ui.RedButton btnCheat;", "btnCheat")
edit("ui/MenuPane.java", "btnMenu = new MenuButton();",
     f"""btnCheat = new {P}.ui.RedButton("C") {{
			@Override
			protected void onClick() {{
				{P}.items.BukuCheat.open();
			}}
		}};
		add( btnCheat );

		btnMenu = new MenuButton();""", "btnCheat = new")
edit("ui/MenuPane.java", "btnMenu.setPos( x + WIDTH - btnMenu.width(), y );",
     "btnMenu.setPos( x + WIDTH - btnMenu.width(), y );\n\t\tbtnCheat.setRect( x + WIDTH - 16, y + 34, 15, 15 );",
     "btnCheat.setRect")
# 6 dan 7: boss sampingan dan musuh baru
def mob(cls, base, hp, dmg_lo, dmg_hi, extra):
    java(f"actors/mobs/{cls}.java", f"""package $P.actors.mobs;

import $P.Dungeon;
import $P.actors.Char;
import $P.actors.buffs.Buff;
import com.watabou.utils.Random;

public class {cls} extends {base} {{

	{{
		HP = HT = {hp};
		EXP = 12;
		maxLvl = 30;
	}}

	@Override
	public int damageRoll() {{
		return Random.NormalIntRange({dmg_lo} + Dungeon.depth/2, {dmg_hi} + Dungeon.depth);
	}}

	@Override
	public int attackSkill(Char target) {{
		return 12 + Dungeon.depth;
	}}
{extra}
}}
""")

def reward(item):
    return f"""
	@Override
	public void die(Object cause) {{
		Dungeon.level.drop(new $P.items.Gold(100 + Dungeon.depth*20), pos).sprite.drop();
		Dungeon.level.drop(new {item}(), pos).sprite.drop();
		super.die(cause);
	}}
"""

def onhit(line):
    return f"""
	@Override
	public int attackProc(Char enemy, int damage) {{
		if (Random.Int(3) == 0) {{
			{line}
		}}
		return super.attackProc(enemy, damage);
	}}
"""

mob("RajaTikus", "Rat", 45, 2, 6, reward("$P.items.food.BuahKehidupan"))
mob("PanglimaTulang", "Skeleton", 80, 3, 9, reward("$P.items.spells.TetesanBerkah"))
mob("JagoanRimba", "Brute", 120, 5, 14, reward("$P.items.food.BuahTenaga"))
mob("GnollRacun", "Gnoll", 20, 1, 5, onhit("Buff.affect(enemy, $P.actors.buffs.Poison.class).set(4f);"))
mob("KelelawarBara", "Bat", 24, 2, 8, onhit("Buff.affect(enemy, $P.actors.buffs.Burning.class).reignite(enemy);"))

props("actors/actors.properties", {
    "actors.mobs.rajatikus.name": "Raja Tikus Got",
    "actors.mobs.rajatikus.desc": "Boss sampingan. Tikus raksasa penjaga lorong atas.",
    "actors.mobs.panglimatulang.name": "Panglima Tulang",
    "actors.mobs.panglimatulang.desc": "Boss sampingan. Kerangka pemimpin pasukan.",
    "actors.mobs.jagoanrimba.name": "Jagoan Rimba",
    "actors.mobs.jagoanrimba.desc": "Boss sampingan. Pukulannya berat.",
    "actors.mobs.gnollracun.name": "Gnoll Racun",
    "actors.mobs.gnollracun.desc": "Senjatanya dilumuri racun.",
    "actors.mobs.kelelawarbara.name": "Kelelawar Bara",
    "actors.mobs.kelelawarbara.desc": "Gigitannya membakar.",
})

M = P + ".actors.mobs."
edit("levels/Level.java", "return Reflection.newInstance(mobsToSpawn.remove(0));", f"""if (Dungeon.depth > 1 && Dungeon.branch == 0) {{
			int special = Random.Int(100);
			if (special < 6) return Dungeon.depth < 9 ? new {M}GnollRacun() : new {M}KelelawarBara();
			if (special == 6) {{
				if (Dungeon.depth < 9) return new {M}RajaTikus();
				if (Dungeon.depth < 17) return new {M}PanglimaTulang();
				return new {M}JagoanRimba();
			}}
		}}

		return Reflection.newInstance(mobsToSpawn.remove(0));""", "RajaTikus")

edit("items/BukuCheat.java", "actors.mobs.Rat.class,",
     "".join(f"actors.mobs.{n}.class,\n\t\t\t\t{P}." for n in
             ("RajaTikus", "PanglimaTulang", "JagoanRimba", "GnollRacun", "KelelawarBara")) + "actors.mobs.Rat.class,",
     "mobs.RajaTikus.class")
# 8, 9, 10: retakan dimensi, lesung ramuan, peluit pendamping
HEAD = """package $P.items;

import $P.Dungeon;
import $P.actors.Actor;
import $P.actors.buffs.Buff;
import $P.actors.hero.Hero;
import $P.actors.mobs.Mob;
import $P.messages.Messages;
import $P.scenes.GameScene;
import $P.sprites.ItemSpriteSheet;
import $P.utils.GLog;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
"""

def item(cls, image, body, extra=""):
    java(f"items/{cls}.java", HEAD + f"""
public class {cls} extends Item {{

	private static final String AC_USE = "USE";

	{{
		image = ItemSpriteSheet.{image};
		defaultAction = AC_USE;
		unique = true;
	}}

	@Override
	public ArrayList<String> actions(Hero hero) {{
		ArrayList<String> actions = super.actions(hero);
		actions.add(AC_USE);
		return actions;
	}}

	@Override
	public void execute(Hero hero, String action) {{
		super.execute(hero, action);
		if (!action.equals(AC_USE)) return;
{body}
	}}

	@Override
	public boolean isUpgradable() {{
		return false;
	}}

	@Override
	public boolean isIdentified() {{
		return true;
	}}
{extra}
}}
""")

item("RetakanDimensi", "STEAK", """
		boolean sentinel = Random.Int(2) == 0;
		int made = 0;
		for (int n : PathFinder.NEIGHBOURS8) {
			int cell = hero.pos + n;
			if (made >= 3 || !Dungeon.level.passable[cell] || Actor.findChar(cell) != null) continue;
			Mob mob = sentinel ? new $P.actors.mobs.Skeleton() : new $P.actors.mobs.Slime();
			mob.pos = cell;
			mob.state = mob.WANDERING;
			GameScene.add(mob);
			Buff.affect(mob, $P.actors.buffs.Berkilau.class);
			made++;
		}
		if (made == 0) {
			GLog.w("Tidak ada ruang.");
			return;
		}
		detach(hero.belongings.backpack);
		GLog.w(sentinel ? "Retakan terbuka: penjaga tulang!" : "Retakan terbuka: makhluk mutan!");
		hero.spend(1f);""")

item("LesungRamuan", "MAGIC_INFUSE", """
		ArrayList<Item> seeds = new ArrayList<>();
		int total = 0;
		for (Item i : hero.belongings.backpack) {
			if (i instanceof $P.plants.Plant.Seed) {
				seeds.add(i);
				total += i.quantity();
			}
		}
		if (total < 2) {
			GLog.w("Butuh 2 biji tanaman.");
			return;
		}
		int need = 2;
		for (Item seed : seeds) {
			while (need > 0 && seed.quantity() > 0) {
				boolean last = seed.quantity() == 1;
				seed.detach(hero.belongings.backpack);
				need--;
				if (last) break;
			}
		}
		Item result;
		switch (Random.Int(4)) {
			case 0: result = new $P.items.food.BuahKilat(); break;
			case 1: result = new $P.items.food.BuahPerisai(); break;
			case 2: result = new $P.items.food.BuahPenawar(); break;
			default: result = new $P.items.food.BuahApi(); break;
		}
		if (!result.collect()) Dungeon.level.drop(result, hero.pos).sprite.drop();
		GLog.p("Hasil racikan: " + result.name());
		hero.spend(1f);""")

item("PeluitPendamping", "WAND_CORRUPTION", """
		for (Mob m : Dungeon.level.mobs.toArray(new Mob[0])) {
			if (m instanceof $P.actors.mobs.npcs.Pendamping) {
				rename(($P.actors.mobs.npcs.Pendamping) m);
				return;
			}
		}
		for (int n : PathFinder.NEIGHBOURS8) {
			int cell = hero.pos + n;
			if (Dungeon.level.passable[cell] && Actor.findChar(cell) == null) {
				$P.actors.mobs.npcs.Pendamping ally = new $P.actors.mobs.npcs.Pendamping();
				ally.pos = cell;
				GameScene.add(ally);
				detach(hero.belongings.backpack);
				hero.spend(1f);
				new PeluitPendamping().collect();
				return;
			}
		}
		GLog.w("Tidak ada ruang.");""", """
	private void rename(final $P.actors.mobs.npcs.Pendamping ally) {
		GameScene.show(new $P.windows.WndTextInput("Nama pendamping", "Tulis nama baru", ally.name(), 20, false, "Simpan", "Batal") {
			@Override
			public void onSelect(boolean positive, String text) {
				if (positive && text.trim().length() > 0) ally.nickname = text.trim();
			}
		});
	}""")

java("actors/mobs/npcs/Pendamping.java", """package $P.actors.mobs.npcs;

import $P.Dungeon;
import $P.actors.Char;
import $P.sprites.GhostSprite;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class Pendamping extends DirectableAlly {

	public String nickname = "Pendamping";

	{
		spriteClass = GhostSprite.class;
		HP = HT = 40;
		defenseSkill = 8;
	}

	@Override
	public String name() {
		return nickname;
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange(2 + Dungeon.depth/3, 6 + Dungeon.depth/2);
	}

	@Override
	public int attackSkill(Char target) {
		return 10 + Dungeon.depth;
	}

	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		bundle.put("nickname", nickname);
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		if (bundle.contains("nickname")) nickname = bundle.getString("nickname");
	}
}
""")

data = {"actors.mobs.npcs.pendamping.name": "Pendamping", "actors.mobs.npcs.pendamping.desc": "Arwah yang menemanimu sampai gugur."}
props("actors/actors.properties", data)
data = {}
for key, name, desc in (
        ("retakandimensi", "Retakan Dimensi", "Membuka retakan berisi 3 musuh berkilau berhadiah."),
        ("lesungramuan", "Lesung Ramuan", "Meracik 2 biji tanaman menjadi buah berefek."),
        ("peluitpendamping", "Peluit Pendamping", "Memanggil satu pendamping. Pakai lagi untuk ganti namanya.")):
    data[f"items.{key}.name"] = name
    data[f"items.{key}.desc"] = desc
    data[f"items.{key}.ac_use"] = "PAKAI"
props("items/items.properties", data)

edit("items/BukuCheat.java", "TongkatTulang.class, GulunganPetir.class,",
     "TongkatTulang.class, GulunganPetir.class,\n\t\t\t\tRetakanDimensi.class, LesungRamuan.class, PeluitPendamping.class,",
     "LesungRamuan.class")
edit("items/BukuCheat.java", '"Paket 4: subclass',
     '"Paket 5-10: tombol C, 3 boss sampingan, 2 musuh, Retakan Dimensi, Lesung Ramuan, Pendamping.\\n\\n"\n\t\t\t\t+ "Paket 4: subclass',
     "Paket 5-10")
for cls in ("RetakanDimensi", "LesungRamuan", "PeluitPendamping"):
    edit("actors/hero/HeroClass.java", "waterskin.collect();",
         f"waterskin.collect();\n\t\tnew {P}.items.{cls}().collect();", f"items.{cls}(")

''', 'arden_zz_paket4_sampai_10.py', 'exec'), {})

exec(compile(r'''
# Arden Dungeon - Menara Sihir (lantai 11-14). Jalan setelah paket 4_sampai_10.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"
M = P + ".actors.mobs."

def edit(rel, anchor, new, marker):
    f = SRC / rel
    t = f.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {rel}: {anchor}"
    f.write_text(t.replace(anchor, new, 1), encoding="utf-8")

(SRC / "actors/mobs/Arsimagus.java").write_text("""package $P.actors.mobs;

import $P.Dungeon;
import $P.items.Generator;
import $P.items.Gold;
import $P.items.scrolls.ScrollOfUpgrade;

public class Arsimagus extends Warlock {

	{
		HP = HT = 150;
		EXP = 20;
		maxLvl = 30;
	}

	@Override
	public void die(Object cause) {
		Dungeon.level.drop(new Gold(400), pos).sprite.drop();
		Dungeon.level.drop(new ScrollOfUpgrade(), pos).sprite.drop();
		Dungeon.level.drop(Generator.random(Generator.Category.WAND), pos).sprite.drop();
		super.die(cause);
	}
}
""".replace("$P", P), encoding="utf-8")

edit("levels/Level.java", "return Reflection.newInstance(mobsToSpawn.remove(0));",
     f"""if (Dungeon.depth >= 11 && Dungeon.depth <= 14 && Dungeon.branch == 0) {{
			int magic = Random.Int(100);
			if (magic < 3) return new {M}Arsimagus();
			if (magic < 15) return new {M}DM100();
			if (magic < 27) return new {M}Warlock();
			if (magic < 35) return new {M}Necromancer();
		}}

		return Reflection.newInstance(mobsToSpawn.remove(0));""", "Arsimagus")

edit("items/BukuCheat.java", "actors.mobs.Rat.class,",
     f"actors.mobs.Arsimagus.class,\n\t\t\t\t{P}.actors.mobs.Rat.class,", "mobs.Arsimagus.class")
edit("items/BukuCheat.java", '"Paket 5-10:',
     '"Menara Sihir: lantai 11-14, boss Arsimagus.\\n\\n"\n\t\t\t\t+ "Paket 5-10:', "Menara Sihir:")

f = Path("core/src/main/assets/messages/actors/actors.properties")
data = {
    "actors.mobs.arsimagus.name": "Arsimagus Menara",
    "actors.mobs.arsimagus.desc": "Penguasa Menara Sihir. Menyimpan gulungan dan tongkat.",
}
old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")
print("Menara Sihir terpasang")

''', 'arden_zz_paket5_menara.py', 'exec'), {})

exec(compile(r'''
# Arden Dungeon - Portal Dimensi dan catatan update rinci. Jalan setelah paket 5.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"
MSG = Path("core/src/main/assets/messages")

def java(rel, text):
    (SRC / rel).write_text(text.replace("$P", P), encoding="utf-8")

def edit(rel, anchor, new, marker):
    f = SRC / rel
    t = f.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {rel}: {anchor}"
    f.write_text(t.replace(anchor, new, 1), encoding="utf-8")

def props(name, data):
    f = MSG / name
    old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
    f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")

def creature(cls, base):
    java(f"actors/mobs/{cls}.java", f"""package $P.actors.mobs;

import $P.Dungeon;
import $P.items.Gold;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class {cls} extends {base} {{

	private boolean leader = false;

	{{
		EXP = 6;
		maxLvl = 30;
	}}

	public void setup(boolean boss) {{
		leader = boss;
		HP = HT = (10 + Dungeon.depth*4) * (boss ? 2 : 1);
	}}

	@Override
	public int damageRoll() {{
		return Random.NormalIntRange(1 + Dungeon.depth/2, 4 + Dungeon.depth);
	}}

	@Override
	public void die(Object cause) {{
		if (leader) {{
			Dungeon.level.drop(new Gold(50 + Dungeon.depth*20), pos).sprite.drop();
			Dungeon.level.drop(new $P.items.spells.TetesanBerkah(), pos).sprite.drop();
		}}
		super.die(cause);
	}}

	@Override
	public void storeInBundle(Bundle bundle) {{
		super.storeInBundle(bundle);
		bundle.put("leader", leader);
	}}

	@Override
	public void restoreFromBundle(Bundle bundle) {{
		super.restoreFromBundle(bundle);
		leader = bundle.getBoolean("leader");
	}}
}}
""")

creature("Sentinel", "DM100")
creature("Mutan", "Slime")

java("items/PortalDimensi.java", """package $P.items;

import $P.Dungeon;
import $P.actors.Actor;
import $P.actors.hero.Hero;
import $P.actors.mobs.Mutan;
import $P.actors.mobs.Sentinel;
import $P.scenes.GameScene;
import $P.sprites.ItemSpriteSheet;
import $P.utils.GLog;
import $P.windows.WndOptions;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public class PortalDimensi extends Item {

	private static final String AC_OPEN = "OPEN";
	private int usedDepth = 0;

	{
		image = ItemSpriteSheet.WAND_CORRUPTION;
		defaultAction = AC_OPEN;
		unique = true;
	}

	@Override
	public ArrayList<String> actions(Hero hero) {
		ArrayList<String> actions = super.actions(hero);
		actions.add(AC_OPEN);
		return actions;
	}

	@Override
	public void execute(final Hero hero, String action) {
		super.execute(hero, action);
		if (!action.equals(AC_OPEN)) return;
		if (usedDepth == Dungeon.depth) {
			GLog.w("Portal belum pulih. Coba di lantai lain.");
			return;
		}
		GameScene.show(new WndOptions("Portal Dimensi", "Pilih pecahan dimensi",
				"Masa depan (Sentinel)", "Dunia mutan", "Batal") {
			@Override
			protected void onSelect(int index) {
				if (index < 2) open(hero, index == 0);
			}
		});
	}

	private void open(Hero hero, boolean future) {
		int made = 0;
		for (int n : PathFinder.NEIGHBOURS8) {
			int cell = hero.pos + n;
			if (made >= 3 || !Dungeon.level.passable[cell] || Actor.findChar(cell) != null) continue;
			if (future) {
				Sentinel mob = new Sentinel();
				mob.setup(made == 0);
				mob.pos = cell;
				mob.state = mob.WANDERING;
				GameScene.add(mob);
			} else {
				Mutan mob = new Mutan();
				mob.setup(made == 0);
				mob.pos = cell;
				mob.state = mob.WANDERING;
				GameScene.add(mob);
			}
			made++;
		}
		if (made == 0) {
			GLog.w("Tidak ada ruang untuk membuka portal.");
			return;
		}
		usedDepth = Dungeon.depth;
		GLog.w(future ? "Sentinel dari masa depan datang!" : "Makhluk mutan merayap keluar!");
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
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		bundle.put("usedDepth", usedDepth);
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		usedDepth = bundle.getInt("usedDepth");
	}
}
""")

props("actors/actors.properties", {
    "actors.mobs.sentinel.name": "Sentinel",
    "actors.mobs.sentinel.desc": "Penjaga dari masa depan yang menembakkan listrik.",
    "actors.mobs.mutan.name": "Mutan",
    "actors.mobs.mutan.desc": "Makhluk lendir dari dimensi rusak.",
})
props("items/items.properties", {
    "items.portaldimensi.name": "Portal Dimensi",
    "items.portaldimensi.ac_open": "BUKA",
    "items.portaldimensi.desc": "Membuka pecahan dimensi sekali per lantai. Pemimpinnya membawa hadiah.",
})

edit("actors/hero/HeroClass.java", "waterskin.collect();",
     f"waterskin.collect();\n\t\tnew {P}.items.PortalDimensi().collect();", "items.PortalDimensi(")
edit("items/BukuCheat.java", "TongkatTulang.class, GulunganPetir.class,",
     "TongkatTulang.class, GulunganPetir.class, PortalDimensi.class,", "PortalDimensi.class")

# catatan update rinci
notes = [
    ("Paket 1: item dasar", "- Tetesan Berkah: level +1, hapus kutukan, beri enchant\n- Buah Kehidupan: HP maksimum +5\n- Buah Tenaga: kekuatan +1\n- Buah Ilmu: pengalaman\n- Nasi Kuning: pulih 10 HP\n- Tongkat Tulang: panggil kerangka\n- Musuh berkilau dan elit"),
    ("Paket 2: buah dan petir", "- Tongkat Tulang bisa di-upgrade, kerangka dilemahkan\n- Buah Kilat, Bayang, Sayap, Mata\n- Buah Batu, Api, Perisai, Penawar\n- Gulungan Petir: sambar musuh terlihat\n- Log crash"),
    ("Paket 3: cheat", "- Ambil item bawaan dan mod\n- Naik level, kekuatan, pulih, emas\n- Lompat lantai 1-26\n- Spawn musuh biasa, berkilau, elit"),
    ("Paket 4: Necromancer", "- Subclass ketiga Mage\n- Musuh mati 25% bangkit jadi kerangka, maksimal 3"),
    ("Paket 5-10: dunia", "- Tombol C di bawah menu\n- Boss: Raja Tikus, Panglima Tulang, Jagoan Rimba\n- Musuh: Gnoll Racun, Kelelawar Bara\n- Retakan Dimensi, Lesung Ramuan, Peluit Pendamping"),
    ("Menara Sihir", "- Lantai 11-14 lebih banyak penyihir\n- Boss Arsimagus: emas, gulungan upgrade, tongkat"),
    ("Portal Dimensi", "- Pilih Sentinel atau Mutan\n- Sekali per lantai\n- Pemimpin memberi emas dan Tetesan Berkah"),
]
q = lambda s: '"' + s.replace("\n", "\\n") + '"'
method = """private void notes(Hero hero) {
		final String[] titles = {%s};
		final String[] details = {%s};
		pages(hero, "Catatan update", titles, 0, i -> GameScene.show(new WndOptions(titles[i], details[i], "< Kembali") {
			@Override
			protected void onSelect(int index) {
				notes(hero);
			}
		}));
	}
""" % (", ".join(q(t) for t, _ in notes), ",\n\t\t\t\t".join(q(d) for _, d in notes))

f = SRC / "items/BukuCheat.java"
t = f.read_text(encoding="utf-8")
a = t.index("private void notes(Hero hero) {")
b = t.index("private void categories(Hero hero) {")
f.write_text(t[:a] + method + "\n\t" + t[b:], encoding="utf-8")
print("Portal Dimensi terpasang")

''', 'arden_zz_paket6_portal.py', 'exec'), {})

