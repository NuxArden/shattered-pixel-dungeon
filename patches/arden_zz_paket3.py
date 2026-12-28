# Arden Dungeon - paket 3: menu cheat. Jalan setelah paket besar dan paket 2.
from pathlib import Path

SRC = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon")
P = "com.shatteredpixel.shatteredpixeldungeon"

(SRC / "items/BukuCheat.java").write_text("""package @.items;

import @.Dungeon;
import @.actors.buffs.Buff;
import @.actors.buffs.Hunger;
import @.actors.hero.Hero;
import @.levels.Level;
import @.messages.Messages;
import @.scenes.GameScene;
import @.scenes.InterlevelScene;
import @.sprites.ItemSpriteSheet;
import @.utils.GLog;
import @.windows.WndOptions;
import com.watabou.noosa.Game;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class BukuCheat extends Item {

	private static final String AC_OPEN = "OPEN";
	private static final int PER_PAGE = 6;

	{
		image = ItemSpriteSheet.MAGIC_INFUSE;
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
	public void execute(Hero hero, String action) {
		super.execute(hero, action);
		if (action.equals(AC_OPEN)) mainMenu(hero);
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	private void mainMenu(Hero hero) {
		GameScene.show(new WndOptions("Menu Cheat", "Lantai " + Dungeon.depth + ", level " + hero.lvl,
				"Item bawaan", "Item mod Arden", "Karakter", "Lompat lantai") {
			@Override
			protected void onSelect(int index) {
				if (index == 0) categories(hero);
				else if (index == 1) modItems(hero);
				else if (index == 2) character(hero);
				else if (index == 3) floors(hero, 0);
			}
		});
	}

	private void categories(Hero hero) {
		final Generator.Category[] cats = {
				Generator.Category.WEP_T1, Generator.Category.WEP_T2, Generator.Category.WEP_T3,
				Generator.Category.WEP_T4, Generator.Category.WEP_T5, Generator.Category.ARMOR,
				Generator.Category.WAND, Generator.Category.RING, Generator.Category.ARTIFACT,
				Generator.Category.POTION, Generator.Category.SCROLL, Generator.Category.STONE,
				Generator.Category.SEED, Generator.Category.FOOD};
		String[] names = {"Senjata T1", "Senjata T2", "Senjata T3", "Senjata T4", "Senjata T5", "Armor",
				"Tongkat sihir", "Cincin", "Artefak", "Ramuan", "Gulungan", "Batu", "Biji", "Makanan"};
		pages(hero, "Item bawaan", names, 0, i -> items(hero, names[i], cats[i].classes));
	}

	private void items(Hero hero, String title, Class<?>[] classes) {
		String[] names = new String[classes.length];
		for (int i = 0; i < classes.length; i++) names[i] = Messages.get(classes[i], "name");
		pages(hero, title, names, 0, i -> give(hero, classes[i]));
	}

	private void modItems(Hero hero) {
		final Class<?>[] classes = {
				TongkatTulang.class, GulunganPetir.class,
				@.items.spells.TetesanBerkah.class,
				@.items.food.BuahKehidupan.class, @.items.food.BuahTenaga.class,
				@.items.food.BuahIlmu.class, @.items.food.NasiKuning.class,
				@.items.food.BuahKilat.class, @.items.food.BuahBayang.class,
				@.items.food.BuahSayap.class, @.items.food.BuahMata.class,
				@.items.food.BuahBatu.class, @.items.food.BuahApi.class,
				@.items.food.BuahPerisai.class, @.items.food.BuahPenawar.class};
		String[] names = new String[classes.length];
		for (int i = 0; i < classes.length; i++) names[i] = "[Mod] " + Messages.get(classes[i], "name");
		pages(hero, "Item mod Arden", names, 0, i -> give(hero, classes[i]));
	}

	private void give(Hero hero, Class<?> cls) {
		Item item = (Item) Reflection.newInstance(cls);
		if (item == null) return;
		item.identify();
		if (!item.collect()) Dungeon.level.drop(item, hero.pos).sprite.drop();
		GLog.p("Diberi: " + item.name());
	}

	private interface Pick {
		void pick(int index);
	}

	private void pages(Hero hero, String title, String[] names, int page, Pick action) {
		int start = page * PER_PAGE;
		int shown = Math.min(PER_PAGE, names.length - start);
		boolean more = start + shown < names.length;
		String[] options = new String[shown + (more ? 2 : 1)];
		for (int i = 0; i < shown; i++) options[i] = names[start + i];
		if (more) options[shown] = "Lanjut >";
		options[options.length - 1] = "< Kembali";
		GameScene.show(new WndOptions(title, "Halaman " + (page + 1), options) {
			@Override
			protected void onSelect(int index) {
				if (index < shown) action.pick(start + index);
				else if (more && index == shown) pages(hero, title, names, page + 1, action);
				else if (page > 0) pages(hero, title, names, page - 1, action);
				else mainMenu(hero);
			}
		});
	}

	private void character(Hero hero) {
		GameScene.show(new WndOptions("Karakter", "Level " + hero.lvl + ", kekuatan " + hero.STR,
				"Level +1", "Level +5", "Kekuatan +1", "Pulihkan HP dan lapar", "Emas +1000", "< Kembali") {
			@Override
			protected void onSelect(int index) {
				if (index == 0 || index == 1) {
					for (int i = 0; i < (index == 0 ? 1 : 5) && hero.lvl < 30; i++) {
						hero.earnExp(hero.maxExp(), BukuCheat.class);
					}
				} else if (index == 2) {
					hero.STR++;
				} else if (index == 3) {
					hero.HP = hero.HT;
					Buff.affect(hero, Hunger.class).satisfy(Hunger.STARVING);
				} else if (index == 4) {
					Dungeon.gold += 1000;
				}
				if (index < 5) character(hero);
				else mainMenu(hero);
			}
		});
	}

	private void floors(Hero hero, int page) {
		String[] names = new String[26];
		for (int i = 0; i < names.length; i++) {
			names[i] = "Lantai " + (i + 1) + ((i + 1) % 5 == 0 ? " (boss)" : "");
		}
		pages(hero, "Lompat lantai", names, page, i -> {
			Level.beforeTransition();
			InterlevelScene.mode = InterlevelScene.Mode.RETURN;
			InterlevelScene.returnDepth = i + 1;
			InterlevelScene.returnBranch = 0;
			InterlevelScene.returnPos = -1;
			Game.switchScene(InterlevelScene.class);
		});
	}
}
""".replace("@", P).replace(f"{P}Override", "@Override"), encoding="utf-8")

hero = SRC / "actors/hero/HeroClass.java"
code = hero.read_text(encoding="utf-8")
if "BukuCheat" not in code:
    assert "waterskin.collect();" in code
    code = code.replace("waterskin.collect();", f"waterskin.collect();\n\t\tnew {P}.items.BukuCheat().collect();", 1)
    hero.write_text(code, encoding="utf-8")

props = Path("core/src/main/assets/messages/items/items.properties")
data = {
    "items.bukucheat.name": "Buku Cheat",
    "items.bukucheat.ac_open": "BUKA",
    "items.bukucheat.desc": "Menu untuk mengetes mod: ambil item, atur karakter, dan lompat lantai.",
}
old = [l for l in props.read_text(encoding="utf-8").splitlines() if l.split("=")[0].strip() not in data]
props.write_text("\n".join(old + [f"{k}={v}" for k, v in data.items()]) + "\n", encoding="utf-8")
print("Paket 3 terpasang")
