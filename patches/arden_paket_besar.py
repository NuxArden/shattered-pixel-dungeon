# Arden Dungeon - PAKET BESAR (sudah termasuk paket 1). Dijalankan GitHub Actions sebelum build.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"

def food(name, image, effect):
    (SRC / "items/food" / (name + ".java")).write_text(f"""package {P}.items.food;

import {P}.actors.buffs.Hunger;
import {P}.actors.hero.Hero;
import {P}.sprites.ItemSpriteSheet;

public class {name} extends Food {{

	{{
		image = ItemSpriteSheet.{image};
		energy = Hunger.HUNGRY/2f;
	}}

	@Override
	protected void satisfy(Hero hero) {{
		super.satisfy(hero);
		{effect}
	}}
}}
""")

food("BuahKehidupan", "RATION", "hero.HTBoost += 5;\n\t\thero.updateHT(true);")
food("BuahTenaga", "PASTY", "hero.STR++;")
food("BuahIlmu", "MEAT", "hero.earnExp(10, getClass());")
food("NasiKuning", "STEAK", "hero.HP = Math.min(hero.HT, hero.HP + 10);")

(SRC / "items/spells/TetesanBerkah.java").write_text(f"""package {P}.items.spells;

import {P}.items.Item;
import {P}.items.armor.Armor;
import {P}.items.scrolls.ScrollOfUpgrade;
import {P}.items.weapon.Weapon;
import {P}.sprites.ItemSpriteSheet;

public class TetesanBerkah extends InventorySpell {{

	{{
		image = ItemSpriteSheet.MAGIC_INFUSE;
	}}

	@Override
	protected boolean usableOnItem(Item item) {{
		return item.isUpgradable();
	}}

	@Override
	protected void onItemSelected(Item item) {{
		item.cursed = false;
		item.cursedKnown = true;
		if (item instanceof Weapon) {{
			Weapon w = (Weapon) item;
			if (w.hasCurseEnchant()) w.enchant(null);
			w.upgrade(w.enchantment != null);
			if (w.enchantment == null) w.enchant();
		}} else if (item instanceof Armor) {{
			Armor a = (Armor) item;
			if (a.hasCurseGlyph()) a.inscribe(null);
			a.upgrade(a.glyph != null);
			if (a.glyph == null) a.inscribe();
		}} else {{
			item.upgrade();
			item.cursed = false;
		}}
		ScrollOfUpgrade.upgrade(curUser);
	}}
}}
""")

# teks
props = Path("core/src/main/assets/messages/items/items.properties")
text = props.read_text(encoding="utf-8")
new = {
    "items.spells.tetesanberkah.name": "Tetesan Berkah",
    "items.spells.tetesanberkah.inv_title": "Berkahi item",
    "items.spells.tetesanberkah.desc": "Menaikkan level, menghapus kutukan, dan memberi kekuatan acak.",
    "items.food.buahkehidupan.name": "Buah Kehidupan",
    "items.food.buahkehidupan.desc": "Menambah HP maksimum 5.",
    "items.food.buahtenaga.name": "Buah Tenaga",
    "items.food.buahtenaga.desc": "Menambah kekuatan 1.",
    "items.food.buahilmu.name": "Buah Ilmu",
    "items.food.buahilmu.desc": "Memberi pengalaman.",
    "items.food.nasikuning.name": "Nasi Kuning",
    "items.food.nasikuning.desc": "Mengenyangkan dan memulihkan 10 HP.",
}
lines = [l for l in text.splitlines() if l.split("=")[0].strip() not in new]
lines += [f"{k}={v}" for k, v in new.items()]
props.write_text("\n".join(lines) + "\n", encoding="utf-8")

# modal awal untuk tes
hero = SRC / "actors/hero/HeroClass.java"
code = hero.read_text(encoding="utf-8")

def add_after(anchor, line):
    global code
    if line.strip() in code:
        return
    assert anchor in code, "Tidak ketemu: " + anchor
    code = code.replace(anchor, anchor + "\n" + line, 1)

enum = "public enum HeroClass {"
imports = [f"import {P}.items.food.{n};" for n in ("BuahKehidupan", "BuahTenaga", "BuahIlmu", "NasiKuning")]
imports.append(f"import {P}.items.spells.TetesanBerkah;")
for imp in imports:
    add_after("import com.watabou.utils.DeviceCompat;", imp)
for line in ("new TetesanBerkah().quantity(3).collect();", "new BuahKehidupan().collect();",
             "new BuahTenaga().collect();", "new BuahIlmu().collect();", "new NasiKuning().collect();"):
    if line == "new TetesanBerkah().quantity(3).collect();" and "new TetesanBerkah()" in code:
        continue
    add_after("waterskin.collect();", "\t\t" + line)
hero.write_text(code, encoding="utf-8")
print("Paket 1 terpasang")

# ===== PAKET BESAR: pengikut, musuh berkilau/elit, drop di lantai =====
def write(rel, pkg, imports, body):
    head = f"package {P}.{pkg};\n\n" + "".join(f"import {i.replace('@', P)};\n" for i in imports)
    (SRC / rel).write_text(head + "\n" + body.lstrip("\n"), encoding="utf-8")

def edit(rel, anchor, new, marker):
    f = SRC / rel
    t = f.read_text(encoding="utf-8")
    if marker in t:
        return
    assert anchor in t, f"Tidak ketemu di {rel}: {anchor}"
    f.write_text(t.replace(anchor, new, 1), encoding="utf-8")

write("actors/mobs/npcs/Pengikut.java", "actors.mobs.npcs",
      ["@.actors.Char", "@.sprites.SkeletonSprite", "@.Dungeon", "com.watabou.utils.Random"], """
public class Pengikut extends DirectableAlly {

	{
		spriteClass = SkeletonSprite.class;
		HP = HT = 30;
		defenseSkill = 8;
	}

	@Override
	public int damageRoll() {
		return Random.NormalIntRange(3 + Dungeon.depth/2, 8 + Dungeon.depth);
	}

	@Override
	public int attackSkill(Char target) {
		return 12 + Dungeon.depth;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange(0, 3);
	}
}
""")

write("items/TongkatTulang.java", "items",
      ["@.Dungeon", "@.actors.Actor", "@.actors.hero.Hero", "@.actors.mobs.Mob",
       "@.actors.mobs.npcs.Pengikut", "@.messages.Messages", "@.scenes.GameScene",
       "@.sprites.ItemSpriteSheet", "@.utils.GLog", "com.watabou.utils.PathFinder", "java.util.ArrayList"], """
public class TongkatTulang extends Item {

	private static final String AC_SUMMON = "SUMMON";

	{
		image = ItemSpriteSheet.WAND_CORRUPTION;
		defaultAction = AC_SUMMON;
		unique = true;
	}

	@Override
	public ArrayList<String> actions(Hero hero) {
		ArrayList<String> actions = super.actions(hero);
		actions.add(AC_SUMMON);
		return actions;
	}

	@Override
	public void execute(Hero hero, String action) {
		super.execute(hero, action);
		if (!action.equals(AC_SUMMON)) return;

		int count = 0;
		for (Mob m : Dungeon.level.mobs.toArray(new Mob[0])) {
			if (m instanceof Pengikut) count++;
		}
		int cost = Math.max(1, hero.HT/5);
		if (count >= 2 || hero.HP <= cost) {
			GLog.w(Messages.get(this, "fail"));
			return;
		}
		for (int n : PathFinder.NEIGHBOURS8) {
			int cell = hero.pos + n;
			if (Dungeon.level.passable[cell] && Actor.findChar(cell) == null) {
				Pengikut ally = new Pengikut();
				ally.pos = cell;
				GameScene.add(ally);
				hero.HP -= cost;
				hero.sprite.operate(hero.pos);
				hero.busy();
				hero.spend(1f);
				return;
			}
		}
		GLog.w(Messages.get(this, "fail"));
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}
}
""")

write("actors/buffs/Berkilau.java", "actors.buffs",
      ["@.Dungeon", "@.items.Gold", "@.items.spells.TetesanBerkah", "com.watabou.utils.Random"], """
public class Berkilau extends Buff {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	@Override
	public void fx(boolean on) {
		if (on) target.sprite.aura(0xFFD700, 6);
		else target.sprite.clearAura();
	}

	@Override
	public void detach() {
		if (!target.isAlive()) {
			Dungeon.level.drop(new Gold(20 + Dungeon.depth*10), target.pos).sprite.drop();
			if (Random.Int(3) == 0) {
				Dungeon.level.drop(new TetesanBerkah(), target.pos).sprite.drop();
			}
		}
		super.detach();
	}
}
""")

# musuh elit (tanpa challenge) dan berkilau
edit("levels/Level.java", "ChampionEnemy.rollForChampion(m);", """ChampionEnemy.rollForChampion(m);
		if (Dungeon.depth > 1 && m.buffs(ChampionEnemy.class).isEmpty()) {
			int roll = Random.Int(100);
			if (roll < 3) {
				m.HT *= 2;
				m.HP = m.HT;
				Buff.affect(m, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Berkilau.class);
			} else if (roll < 6) {
				Buff.affect(m, ChampionEnemy.Blazing.class);
			} else if (roll < 9) {
				Buff.affect(m, ChampionEnemy.Projecting.class);
			}
		}""", "buffs.Berkilau")

# item baru muncul di lantai
food_line = "addItemToSpawn(Generator.random(Generator.Category.FOOD));"
pk = f"{P}.items"
edit("levels/Level.java", food_line, food_line + f"""
			if (Random.Int(3) == 0) {{
				switch (Random.Int(4)) {{
					case 0: addItemToSpawn(new {pk}.food.BuahKehidupan()); break;
					case 1: addItemToSpawn(new {pk}.food.BuahTenaga()); break;
					case 2: addItemToSpawn(new {pk}.food.BuahIlmu()); break;
					default: addItemToSpawn(new {pk}.food.NasiKuning()); break;
				}}
			}}
			if (Random.Int(5) == 0) addItemToSpawn(new {pk}.spells.TetesanBerkah());""", "food.BuahKehidupan")

# tongkat jadi modal awal semua class
edit("actors/hero/HeroClass.java", "waterskin.collect();",
     f"waterskin.collect();\n\t\tnew {P}.items.TongkatTulang().collect();", "TongkatTulang")

def add_props(path, data):
    f = Path(path)
    old = [l for l in f.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
    f.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")

add_props("core/src/main/assets/messages/items/items.properties", {
    "items.tongkattulang.name": "Tongkat Tulang",
    "items.tongkattulang.ac_summon": "PANGGIL",
    "items.tongkattulang.fail": "Tongkat tidak bisa dipakai sekarang.",
    "items.tongkattulang.desc": "Memanggil kerangka pengikut, maksimal 2. Memakai 1/5 HP maksimum.",
})
add_props("core/src/main/assets/messages/actors/actors.properties", {
    "actors.mobs.npcs.pengikut.name": "Pengikut Tulang",
    "actors.mobs.npcs.pengikut.desc": "Kerangka yang setia bertarung untukmu.",
    "actors.buffs.berkilau.name": "Berkilau",
    "actors.buffs.berkilau.desc": "Musuh langka dengan HP ganda dan hadiah lebih.",
})
print("Paket besar terpasang")
