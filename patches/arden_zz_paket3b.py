# Arden Dungeon - paket 3b: spawn musuh dan catatan update. Jalan setelah paket 3.
from pathlib import Path

P = "com.shatteredpixel.shatteredpixeldungeon"
f = Path("core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/items/BukuCheat.java")
code = f.read_text(encoding="utf-8")

def swap(anchor, new):
    global code
    assert anchor in code, "Tidak ketemu: " + anchor
    code = code.replace(anchor, new, 1)

if "spawnList" not in code:
    swap('"Item bawaan", "Item mod Arden", "Karakter", "Lompat lantai") {',
         '"Item bawaan", "Item mod Arden", "Karakter", "Lompat lantai", "Spawn musuh", "Catatan update") {')
    swap("else if (index == 3) floors(hero, 0);",
         """else if (index == 3) floors(hero, 0);
				else if (index == 4) spawnList(hero);
				else if (index == 5) notes(hero);""")

    mobs = ["Rat", "Snake", "Gnoll", "Swarm", "Crab", "Slime", "Skeleton", "Thief", "DM100", "Guard",
            "Necromancer", "Bat", "Brute", "Spinner", "DM200", "Ghoul", "Warlock", "Monk", "Golem",
            "Succubus", "Eye", "Scorpio"]
    classes = ",\n\t\t\t\t".join(f"{P}.actors.mobs.{m}.class" for m in mobs)

    methods = """
	private void spawnList(Hero hero) {
		final Class<?>[] classes = {
				@CLASSES@};
		String[] names = new String[classes.length];
		for (int i = 0; i < classes.length; i++) names[i] = Messages.get(classes[i], "name");
		pages(hero, "Spawn musuh", names, 0, i -> spawnType(hero, classes[i]));
	}

	private void spawnType(Hero hero, Class<?> cls) {
		GameScene.show(new WndOptions(Messages.get(cls, "name"), "Pilih jenis",
				"Biasa", "Berkilau", "Elit api", "< Kembali") {
			@Override
			protected void onSelect(int index) {
				if (index < 3) spawn(hero, cls, index);
				else spawnList(hero);
			}
		});
	}

	private void spawn(Hero hero, Class<?> cls, int type) {
		for (int n : com.watabou.utils.PathFinder.NEIGHBOURS8) {
			int cell = hero.pos + n;
			if (!Dungeon.level.passable[cell] || @P@.actors.Actor.findChar(cell) != null) continue;
			@P@.actors.mobs.Mob mob = (@P@.actors.mobs.Mob) Reflection.newInstance(cls);
			if (mob == null) return;
			mob.pos = cell;
			mob.state = mob.WANDERING;
			GameScene.add(mob);
			if (type == 1) {
				mob.HT *= 2;
				mob.HP = mob.HT;
				Buff.affect(mob, @P@.actors.buffs.Berkilau.class);
			} else if (type == 2) {
				Buff.affect(mob, @P@.actors.buffs.ChampionEnemy.Blazing.class);
			}
			GLog.w("Muncul: " + mob.name() + ", HP " + mob.HP);
			return;
		}
		GLog.w("Tidak ada petak kosong di sekitarmu.");
	}

	private void notes(Hero hero) {
		GameScene.show(new WndOptions("Catatan update",
				"Paket 3b: spawn musuh, catatan update.\\n\\n"
				+ "Paket 3: Buku Cheat (item, karakter, lompat lantai).\\n\\n"
				+ "Paket 2: tongkat bisa di-upgrade, kerangka dilemahkan, 8 buah, Gulungan Petir, log crash.\\n\\n"
				+ "Paket 1: Tetesan Berkah, 4 buah, Tongkat Tulang, musuh berkilau dan elit.",
				"< Kembali") {
			@Override
			protected void onSelect(int index) {
				mainMenu(hero);
			}
		});
	}
""".replace("@CLASSES@", classes).replace("@P@", P)

    swap("\n\tprivate void categories(Hero hero) {", methods + "\n\tprivate void categories(Hero hero) {")
    f.write_text(code, encoding="utf-8")
print("Paket 3b terpasang")
