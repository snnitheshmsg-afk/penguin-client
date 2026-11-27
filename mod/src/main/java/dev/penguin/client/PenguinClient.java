package dev.penguin.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.resources.Identifier;

/**
 * Penguin Client entrypoint.
 *
 * - Registers the Right Shift keybind that opens the Penguin menu (rebindable in Controls).
 * - Keeps the window title as "Minecraft Penguin Client".
 *
 * Deliberately contains no gameplay-affecting code: every feature (HUDs, zoom, crystals, performance) comes from
 * the mods in the pack, and this menu is the one place to configure all of them.
 */
public class PenguinClient implements ClientModInitializer {
    public static final String TITLE = "Minecraft Penguin Client";

    private static KeyMapping menuKey;
    private int ticks;

    @Override
    public void onInitializeClient() {
        KeyMapping.Category category = KeyMapping.Category.register(
                Identifier.fromNamespaceAndPath("penguinclient", "main"));

        menuKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.penguinclient.menu",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_RSHIFT,
                category));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            // Vanilla rewrites the title on some events, so re-apply it every few seconds (cheap string set).
            if (ticks++ % 60 == 0) {
                client.getWindow().setTitle(TITLE);
            }

            // consumeClick only fires while no screen is open, so the menu always returns to the game on close.
            while (menuKey.consumeClick()) {
                client.gui.setScreen(new PenguinScreen(null));
            }
        });
    }
}
