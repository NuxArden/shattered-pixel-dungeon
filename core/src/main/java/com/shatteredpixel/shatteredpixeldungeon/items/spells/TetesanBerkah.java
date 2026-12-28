package com.shatteredpixel.shatteredpixeldungeon.items.spells;

import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

public class TetesanBerkah extends InventorySpell {

	{
		image = ItemSpriteSheet.MAGIC_INFUSE;
	}

	@Override
	protected boolean usableOnItem(Item item) {
		return item.isUpgradable();
	}

	@Override
	protected void onItemSelected(Item item) {
		item.cursed = false;
		item.cursedKnown = true;

		if (item instanceof Weapon) {
			Weapon w = (Weapon) item;
			if (w.hasCurseEnchant()) w.enchant(null);
			w.upgrade(w.enchantment != null);
		} else if (item instanceof Armor) {
			Armor a = (Armor) item;
			if (a.hasCurseGlyph()) a.inscribe(null);
			a.upgrade(a.glyph != null);
		} else {
			item.upgrade();
			item.cursed = false;
		}

		ScrollOfUpgrade.upgrade(curUser);
	}
}
