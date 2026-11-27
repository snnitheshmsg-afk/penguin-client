package dev.penguin.client;

import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.loader.api.ModContainer;
import net.fabricmc.loader.api.metadata.ModMetadata;
import net.fabricmc.loader.api.metadata.CustomValue;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.StringWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * The Penguin menu: one button per installed mod that has a settings screen, opened through Mod Menu.
 * Uses only vanilla widgets so it stays compatible with the resource-pack theme in this jar.
 */
public class PenguinScreen extends Screen {
    private static final int PER_PAGE = 12;
    private static final int MAX_ENTRIES = 60;
    private static final Set<String> SKIP = Set.of(
            "minecraft", "java", "fabricloader", "mixinextras", "penguinclient", "modmenu", "fabric-api");

    private record Entry(String name, Screen screen) {}

    private final Screen parent;
    private final List<Entry> entries = new ArrayList<>();
    private boolean discovered;
    private int page;

    public PenguinScreen(Screen parent) {
        super(Component.translatable("penguinclient.menu.title"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        if (!discovered) {
            discover();
            discovered = true;
        }

        int cx = this.width / 2;
        int pages = Math.max(1, (entries.size() + PER_PAGE - 1) / PER_PAGE);
        page = Math.min(page, pages - 1);

        StringWidget title = new StringWidget(
                0, 12, this.width, 12,
                Component.translatable("penguinclient.menu.title").withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD),
                this.font);
        title.alignCenter();
        this.addRenderableWidget(title);

        StringWidget sub = new StringWidget(
                0, 26, this.width, 10,
                Component.translatable("penguinclient.menu.subtitle").withStyle(ChatFormatting.DARK_PURPLE),
                this.font);
        sub.alignCenter();
        this.addRenderableWidget(sub);

        if (entries.isEmpty()) {
            StringWidget empty = new StringWidget(
                    0, 90, this.width, 10, Component.translatable("penguinclient.menu.empty"), this.font);
            empty.alignCenter();
            this.addRenderableWidget(empty);
        }

        int start = page * PER_PAGE;
        for (int i = 0; i < PER_PAGE && start + i < entries.size(); i++) {
            Entry entry = entries.get(start + i);
            int col = i % 2;
            int row = i / 2;
            int x = col == 0 ? cx - 154 : cx + 4;
            int y = 48 + row * 22;
            this.addRenderableWidget(Button.builder(
                            Component.literal(shorten(entry.name())).withStyle(ChatFormatting.LIGHT_PURPLE),
                            b -> Minecraft.getInstance().gui.setScreen(entry.screen()))
                    .bounds(x, y, 150, 20)
                    .build());
        }

        int navY = 48 + 6 * 22 + 6;
        Button prev = Button.builder(Component.translatable("penguinclient.menu.prev"), b -> {
            page--;
            this.rebuildWidgets();
        }).bounds(cx - 154, navY, 60, 20).build();
        prev.active = page > 0;
        this.addRenderableWidget(prev);

        StringWidget pageLabel = new StringWidget(
                cx - 90, navY + 5, 180, 10,
                Component.translatable("penguinclient.menu.page", page + 1, pages), this.font);
        pageLabel.alignCenter();
        this.addRenderableWidget(pageLabel);

        Button next = Button.builder(Component.translatable("penguinclient.menu.next"), b -> {
            page++;
            this.rebuildWidgets();
        }).bounds(cx + 94, navY, 60, 20).build();
        next.active = page < pages - 1;
        this.addRenderableWidget(next);

        this.addRenderableWidget(Button.builder(
                        Component.translatable("penguinclient.menu.done"), b -> this.onClose())
                .bounds(cx - 100, this.height - 26, 200, 20)
                .build());
    }

    @Override
    public void onClose() {
        Minecraft.getInstance().gui.setScreen(parent);
    }

    private void discover() {
        for (ModContainer mod : FabricLoader.getInstance().getAllMods()) {
            if (entries.size() >= MAX_ENTRIES) break;
            ModMetadata meta = mod.getMetadata();
            String id = meta.getId();
            if (SKIP.contains(id) || id.startsWith("fabric-") || mod.getContainingMod().isPresent() || isLibrary(meta)) {
                continue;
            }
            Screen screen = configScreen(id, this);
            if (screen != null) {
                entries.add(new Entry(meta.getName(), screen));
            }
        }
        entries.sort((a, b) -> a.name().compareToIgnoreCase(b.name()));
    }

    /** Mod Menu's own "library" badge, so config-less helper libraries never show up. */
    private static boolean isLibrary(ModMetadata meta) {
        try {
            CustomValue mm = meta.getCustomValue("modmenu");
            if (mm == null || mm.getType() != CustomValue.CvType.OBJECT) return false;
            CustomValue badges = mm.getAsObject().get("badges");
            if (badges == null || badges.getType() != CustomValue.CvType.ARRAY) return false;
            for (CustomValue v : badges.getAsArray()) {
                if (v.getType() == CustomValue.CvType.STRING && "library".equals(v.getAsString())) return true;
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

    /** Reflection keeps Mod Menu a soft dependency: without it the menu is simply empty instead of crashing. */
    private static Screen configScreen(String modId, Screen parent) {
        try {
            Class<?> modMenu = Class.forName("com.terraformersmc.modmenu.ModMenu");
            Method m = modMenu.getMethod("getConfigScreen", String.class, Screen.class);
            Object result = m.invoke(null, modId, parent);
            return result instanceof Screen s ? s : null;
        } catch (Throwable t) {
            return null;
        }
    }

    private static String shorten(String s) {
        return s.length() <= 24 ? s : s.substring(0, 23) + "…";
    }
}
