import pygame, sys, os, json, random, math, time
from pygame.locals import *

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SAVE_FILE = os.path.join(DATA_DIR, "save_gui.json")
os.makedirs(DATA_DIR, exist_ok=True)

FPS = 30

MUSHROOM_TYPES = {
    "Button": {"grow_seconds": 6, "sell_price": 6},
    "Shiitake": {"grow_seconds": 12, "sell_price": 15},
    "Oyster": {"grow_seconds": 10, "sell_price": 11},
    "Glowcap": {"grow_seconds": 24, "sell_price": 85},
    "Royal": {"grow_seconds": 40, "sell_price": 300},
}

def default_state():
    return {
        "coins": 150,
        "plots": [],
        "inventory": {k:0 for k in MUSHROOM_TYPES},
        "storage_capacity": 60,
        "growth_speed": 1.0,
        "auto_planters": 0,
        "auto_harvesters": 0,
        "upgrades": {},
        "achievements": {},
        "quests": [],
        "prestige_points": 0,
        "prestige_level": 0,
        "prestige_upgrades": {},
        "_meta":{},
        "market_mod": 1.0,
    }

ACHIEVEMENTS = [
    {"id":"spore_baby","name":"Spore Baby","desc":"Plant 1 spore","levels":[1,25,200]},
    {"id":"farm_hand","name":"Farm Hand Mouse Lizard","desc":"Harvest 50 mushrooms","levels":[50,250,1000]},
    {"id":"mushroom_master","name":"Mushroom Whisperer","desc":"Have 100 mushrooms in inventory","levels":[100,500,2000]},
    {"id":"automation","name":"Lazy Genius","desc":"Buy 1 auto-planter","levels":[1,10,50]},
    {"id":"tycoon","name":"Small Fungus Tycoon","desc":"Reach $5,000 coins","levels":[5000,25000,100000]},
    {"id":"glow_finder","name":"Glow Getter","desc":"Harvest a Glowcap","levels":[1,10,50]},
    {"id":"prestige_god","name":"Prestiged Again","desc":"Prestige once","levels":[1,4,12]},
]

def save_game(state):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def load_game():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return default_state()

pygame.init()

# Start in fullscreen mode by default:
info = pygame.display.Info()
SCREEN_W, SCREEN_H = info.current_w, info.current_h
fullscreen = True
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
pygame.display.set_caption("Mushroom Tycoon")
clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 20)
bigfont = pygame.font.SysFont(None, 28)
titlefont = pygame.font.SysFont(None, 38)

def draw_text(surf, text, pos, color=(255,255,255), fnt=None):
    if fnt is None:
        fnt = font
    surf.blit(fnt.render(text, True, color), pos)

def draw_button(surf, rect, text, active=True):
    color = (90,160,90) if active else (70,90,70)
    pygame.draw.rect(surf, color, rect, border_radius=8)
    text_surf = bigfont.render(text, True, (255,255,255) if active else (180,180,180))
    text_rect = text_surf.get_rect(center=rect.center)
    surf.blit(text_surf, text_rect)

def total_planted(state):
    return state.get('_meta', {}).get('total_planted', 0)

def harvest_ready(state):
    now = time.time()
    harvested = 0
    remaining = []
    for p in state['plots']:
        if now - p['planted_at'] >= p['grow_time']:
            if sum(state['inventory'].values()) < state['storage_capacity']:
                state['inventory'][p['type']] += 1
                harvested += 1
                meta = state.setdefault('_meta',{})
                meta['total_harvested'] = meta.get('total_harvested',0) + 1
                if p['type'] == 'Glowcap':
                    meta['glow_harvested'] = meta.get('glow_harvested',0) + 1
            else:
                pass
        else:
            remaining.append(p)
    state['plots'] = remaining
    return harvested

def apply_random_event(state):
    if random.random() < 0.025:
        ev = random.choice(['rain','pests','market_boom','market_crash','golden_find'])
        if ev == 'rain':
            state['growth_speed'] *= 0.92
            return "A gentle rain speeds growth a bit."
        elif ev == 'pests':
            for k in state['inventory']:
                if state['inventory'][k] > 0 and random.random() < 0.35:
                    eaten = random.randint(0, max(1, state['inventory'][k]//3))
                    state['inventory'][k] -= eaten
            return "Pests nibble at your stock..."
        elif ev == 'market_boom':
            state['market_mod'] *= 1.35
            return "Market surge! Prices higher for a while."
        elif ev == 'market_crash':
            state['market_mod'] *= 0.65
            return "Market downturn. Prices dip."
        elif ev == 'golden_find':
            bonus = 150 + state.get('prestige_level',0)*20
            state['coins'] += bonus
            return f"You found a shiny mushroom! +${bonus}"
    state['market_mod'] += (1.0 - state.get('market_mod',1.0)) * 0.06
    return None

def check_achievements(state):
    unlocked = []
    for a in ACHIEVEMENTS:
        aid = a['id']
        cur = state.get('achievements',{}).get(aid,0)
        levels = a['levels']
        if aid == 'spore_baby':
            val = total_planted(state)
        elif aid == 'farm_hand':
            val = state.get('_meta',{}).get('total_harvested',0)
        elif aid == 'mushroom_master':
            val = sum(state['inventory'].values())
        elif aid == 'automation':
            val = state.get('auto_planters',0)
        elif aid == 'tycoon':
            val = state.get('coins',0)
        elif aid == 'glow_finder':
            val = state.get('_meta',{}).get('glow_harvested',0)
        elif aid == 'prestige_god':
            val = state.get('prestige_level',0)
        else:
            val = 0
        while cur < len(levels) and val >= levels[cur]:
            cur += 1
            unlocked.append((aid,cur))
        if cur > 0:
            state.setdefault('achievements',{})[aid] = cur
    return unlocked

def prestige(state):
    pts = max(1, int(math.log10(max(1, state.get('coins',0)+1))))
    state['prestige_points'] += pts
    state['prestige_level'] += 1
    state['growth_speed'] *= 0.94
    keep = {'prestige_points': state['prestige_points'], 'prestige_level': state['prestige_level'], 'prestige_upgrades': state.get('prestige_upgrades',{}), 'upgrades': {}}
    if state.get('upgrades',{}).get('rare_lab'):
        keep['upgrades'] = {'rare_lab': True}
    new = default_state()
    new.update(keep)
    return new

def automation_tick(state):
    for _ in range(state.get('auto_planters',0)):
        cost = max(1, int(MUSHROOM_TYPES['Button']['grow_seconds'] / 4))
        if state['coins'] >= cost:
            state['coins'] -= cost
            grow = max(1, int(MUSHROOM_TYPES['Button']['grow_seconds'] * state['growth_speed']))
            state['plots'].append({"type": 'Button', "planted_at": time.time(), "grow_time": grow})
    if state.get('auto_harvesters',0) > 0:
        harvest_ready(state)

def draw_tab_buttons(screen, current_tab):
    tabs = ['Farm', 'Achievements', 'Inventory', 'Sell', 'Prestige']
    tab_rects = {}
    x = 20
    y = 8
    w, h = 140, 40
    spacing = 150
    for tab in tabs:
        rect = pygame.Rect(x, y, w, h)
        is_active = (tab.lower() == current_tab)
        color = (40, 140, 40) if is_active else (30, 90, 30)
        pygame.draw.rect(screen, color, rect, border_radius=8)
        draw_text(screen, tab, (x + 30, y + 10), (255,255,255), bigfont)
        tab_rects[tab.lower()] = rect
        x += spacing
    return tab_rects

def draw_farm_ui(screen, state):
    farm_panel_rect = pygame.Rect(20, 60, SCREEN_W - 40, SCREEN_H - 130)
    pygame.draw.rect(screen, (90,130,90), farm_panel_rect, border_radius=12)

    draw_text(screen, f"Coins: ${state['coins']}", (40, 70), (255,255,200), bigfont)
    draw_text(screen, f"Storage: {sum(state['inventory'].values())}/{state['storage_capacity']}", (240, 70), (255,255,200), bigfont)
    draw_text(screen, f"Prestige Lv: {state.get('prestige_level',0)}  PP: {state.get('prestige_points',0)}", (440, 70), (255,255,200), bigfont)

    plots_area = pygame.Rect(20, 110, 700, 550)
    pygame.draw.rect(screen, (115,170,120), plots_area, border_radius=12)

    cols, rows = 6, 5
    plot_w, plot_h = 110, 90
    margin = 8
    color_map = {'Button':(230,220,200),'Shiitake':(180,100,70),'Oyster':(200,180,220),'Glowcap':(100,180,255),'Royal':(220,180,80)}
    now = time.time()
    for i in range(cols*rows):
        col = i % cols
        row = i // cols
        x = plots_area.x + col*(plot_w + margin) + 8
        y = plots_area.y + row*(plot_h + margin) + 8
        rect = pygame.Rect(x, y, plot_w, plot_h)
        pygame.draw.rect(screen, (95,135,95), rect, border_radius=8)
        if i < len(state['plots']):
            p = state['plots'][i]
            elapsed = now - p['planted_at']
            prog = min(1.0, elapsed / max(1, p['grow_time']))
            mx, my = rect.centerx, rect.centery - 6
            colr = color_map.get(p['type'], (200,160,120))
            pygame.draw.circle(screen, colr, (mx, my), int(18 + prog*12))
            pygame.draw.rect(screen, (40,40,40), (x+8,y+plot_h-18, plot_w-16, 10), border_radius=4)
            pygame.draw.rect(screen, (140,220,140), (x+8,y+plot_h-18, int((plot_w-16)*prog), 10), border_radius=4)
            draw_text(screen, p['type'], (x+10,y+10), (0,0,0), bigfont)
        else:
            draw_text(screen, "Empty", (x+10,y+10), (255,255,255), bigfont)

    panel_x = plots_area.right + 20
    panel_y = plots_area.y
    panel_w = SCREEN_W - panel_x - 20
    panel_h = plots_area.height
    pygame.draw.rect(screen, (60,90,60), (panel_x, panel_y, panel_w, panel_h), border_radius=12)

    draw_text(screen, "Plant Mushrooms", (panel_x + 20, panel_y + 20), (255,255,255), bigfont)
    btn_w, btn_h = panel_w - 40, 46
    spacing = 56
    for idx, mtype in enumerate(MUSHROOM_TYPES):
        rect = pygame.Rect(panel_x + 20, panel_y + 60 + idx*spacing, btn_w, btn_h)
        price = max(1, int(MUSHROOM_TYPES[mtype]['grow_seconds'] / 4))
        draw_button(screen, rect, f"Plant {mtype} (Cost {price})")

    draw_text(screen, "Upgrades", (panel_x + 20, panel_y + 60 + len(MUSHROOM_TYPES)*spacing + 10), (255,255,255), bigfont)
    UPGRADES = [
        {"id":"storage_25","name":"Increase Storage +25","cost":40,"apply": lambda s: s.update({"storage_capacity": s["storage_capacity"]+25})},
        {"id":"growth_10","name":"Fertilizer (10% faster)","cost":85,"apply": lambda s: s.update({"growth_speed": s["growth_speed"]*0.9})},
        {"id":"auto_planter","name":"Auto-Planter","cost":160,"apply": lambda s: s.update({"auto_planters": s.get("auto_planters",0)+1})},
        {"id":"auto_harvester","name":"Auto-Harvester","cost":300,"apply": lambda s: s.update({"auto_harvesters": s.get("auto_harvesters",0)+1})},
        {"id":"rare_lab","name":"Rare Growth Lab (unlock Royal)","cost":2000,"apply": lambda s: s.setdefault('upgrades',{}).update({'rare_lab':True})},
    ]
    uy = panel_y + 100 + len(MUSHROOM_TYPES)*spacing
    for idx, u in enumerate(UPGRADES):
        rect = pygame.Rect(panel_x + 20, uy + idx*spacing, btn_w, btn_h)
        draw_button(screen, rect, f"{u['name']} - ${u['cost']}")

def draw_achievements_ui(screen, state):
    screen.fill((30, 50, 30))
    draw_text(screen, "Achievements", (30, 60), (255,255,255), titlefont)
    x, y = 30, 110
    spacing_y = 60
    for a in ACHIEVEMENTS:
        lvl = state.get('achievements',{}).get(a['id'],0)
        draw_text(screen, f"{a['name']} - Level {lvl}", (x, y), (200,200,200), bigfont)
        draw_text(screen, f"{a['desc']}", (x + 300, y + 8), (160,160,160), font)
        y += spacing_y

def draw_inventory_ui(screen, state):
    screen.fill((35,35,70))
    draw_text(screen, "Inventory", (30, 60), (255,255,255), titlefont)
    x, y = 30, 110
    spacing_y = 40
    total_items = sum(state['inventory'].values())
    draw_text(screen, f"Total Mushrooms: {total_items}", (x, y), (255,255,255), bigfont)
    y += 50
    for mtype, qty in state['inventory'].items():
        draw_text(screen, f"{mtype}: {qty}", (x, y), (200,200,255), bigfont)
        y += spacing_y

def draw_sell_ui(screen, state):
    screen.fill((70,35,35))
    draw_text(screen, "Sell Mushrooms", (30, 60), (255,255,255), titlefont)
    x, y = 30, 110
    spacing_y = 50
    btn_w, btn_h = 300, 44

    for idx, (mtype, data) in enumerate(MUSHROOM_TYPES.items()):
        qty = state['inventory'].get(mtype,0)
        price = int(data['sell_price'] * state.get('market_mod', 1.0))
        rect = pygame.Rect(x, y + idx*spacing_y, btn_w, btn_h)
        can_sell = qty > 0
        draw_button(screen, rect, f"Sell {mtype} x{qty} (${price} each)", active=can_sell)

def draw_prestige_ui(screen, state):
    screen.fill((50,50,50))
    draw_text(screen, "Prestige", (30, 60), (255,255,255), titlefont)
    draw_text(screen, f"Prestige Level: {state.get('prestige_level',0)}", (30, 120), (255,255,255), bigfont)
    draw_text(screen, f"Prestige Points: {state.get('prestige_points',0)}", (30, 170), (255,255,255), bigfont)

    btn_rect = pygame.Rect(30, 230, 250, 50)
    can_prestige = state['coins'] >= 1000 or state.get('prestige_level',0) >= 1
    draw_button(screen, btn_rect, "Prestige Now", active=can_prestige)
    return btn_rect, can_prestige

def toggle_fullscreen(current_fullscreen):
    global SCREEN_W, SCREEN_H, screen
    if current_fullscreen:
        SCREEN_W, SCREEN_H = 1100, 720
        screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        return False
    else:
        info = pygame.display.Info()
        SCREEN_W, SCREEN_H = info.current_w, info.current_h
        screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
        return True

def main():
    global screen, fullscreen, SCREEN_W, SCREEN_H
    state = load_game()
    current_tab = 'farm'
    event_message = None
    event_message_end = 0
    last_auto_tick = time.time()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        now = time.time()

        for event in pygame.event.get():
            if event.type == QUIT:
                save_game(state)
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN:
                if event.key == K_F11:
                    fullscreen = toggle_fullscreen(fullscreen)
            elif event.type == MOUSEBUTTONDOWN:
                mx, my = event.pos
                tab_rects = draw_tab_buttons(screen, current_tab)
                for tab, rect in tab_rects.items():
                    if rect.collidepoint(mx, my):
                        current_tab = tab
                        break

                if current_tab == 'farm':
                    panel_x = 20 + 6*(110+8) + 20
                    panel_y = 110
                    btn_w, btn_h = 360, 46
                    spacing = 56
                    for idx, mtype in enumerate(MUSHROOM_TYPES):
                        rect = pygame.Rect(panel_x + 20, panel_y + 60 + idx*spacing, btn_w, btn_h)
                        price = max(1, int(MUSHROOM_TYPES[mtype]['grow_seconds'] / 4))
                        if rect.collidepoint(mx, my):
                            if state['coins'] >= price:
                                state['coins'] -= price
                                grow = max(1, int(MUSHROOM_TYPES[mtype]['grow_seconds'] * state['growth_speed']))
                                state['plots'].append({"type": mtype, "planted_at": now, "grow_time": grow})
                            break

                    uy = panel_y + 100 + len(MUSHROOM_TYPES)*spacing
                    UPGRADES = [
                        {"id":"storage_25","name":"Increase Storage +25","cost":40,"apply": lambda s: s.update({"storage_capacity": s["storage_capacity"]+25})},
                        {"id":"growth_10","name":"Fertilizer (10% faster)","cost":85,"apply": lambda s: s.update({"growth_speed": s["growth_speed"]*0.9})},
                        {"id":"auto_planter","name":"Auto-Planter","cost":160,"apply": lambda s: s.update({"auto_planters": s.get("auto_planters",0)+1})},
                        {"id":"auto_harvester","name":"Auto-Harvester","cost":300,"apply": lambda s: s.update({"auto_harvesters": s.get("auto_harvesters",0)+1})},
                        {"id":"rare_lab","name":"Rare Growth Lab (unlock Royal)","cost":2000,"apply": lambda s: s.setdefault('upgrades',{}).update({'rare_lab':True})},
                    ]
                    for idx, u in enumerate(UPGRADES):
                        rect = pygame.Rect(panel_x + 20, uy + idx*spacing, btn_w, btn_h)
                        if rect.collidepoint(mx, my):
                            if state['coins'] >= u['cost']:
                                state['coins'] -= u['cost']
                                u['apply'](state)
                            break

                elif current_tab == 'sell':
                    x, y = 30, 110
                    spacing_y = 50
                    btn_w, btn_h = 300, 44
                    for idx, (mtype, data) in enumerate(MUSHROOM_TYPES.items()):
                        qty = state['inventory'].get(mtype,0)
                        price = int(data['sell_price'] * state.get('market_mod', 1.0))
                        rect = pygame.Rect(x, y + idx*spacing_y, btn_w, btn_h)
                        if rect.collidepoint(mx, my) and qty > 0:
                            gained = qty * price
                            state['coins'] += gained
                            state['inventory'][mtype] = 0
                            event_message = f"Sold {qty} {mtype} mushrooms for ${gained}"
                            event_message_end = now + 3.0
                            break

                elif current_tab == 'prestige':
                    btn_rect, can_prestige = draw_prestige_ui(screen, state)
                    if can_prestige and btn_rect.collidepoint(mx, my):
                        state = prestige(state)
                        event_message = "Prestiged! Game reset with bonuses."
                        event_message_end = now + 3.0

        if now - last_auto_tick > 2.0:
            harvest_ready(state)
            automation_tick(state)
            last_auto_tick = now

        if random.random() < 0.02:
            msg = apply_random_event(state)
            if msg:
                event_message = msg
                event_message_end = now + 3.0

        unlocked = check_achievements(state)
        if unlocked:
            event_message = f"Achievement(s) unlocked!"
            event_message_end = now + 3.0

        screen.fill((20,20,20))
        draw_tab_buttons(screen, current_tab)

        if current_tab == 'farm':
            draw_farm_ui(screen, state)
        elif current_tab == 'achievements':
            draw_achievements_ui(screen, state)
        elif current_tab == 'inventory':
            draw_inventory_ui(screen, state)
        elif current_tab == 'sell':
            draw_sell_ui(screen, state)
        elif current_tab == 'prestige':
            draw_prestige_ui(screen, state)

        if event_message and now < event_message_end:
            remaining = event_message_end - now
            text = f"{event_message} ({remaining:.1f}s)"
            surf = bigfont.render(text, True, (255, 255, 50))
            rect = surf.get_rect(center=(SCREEN_W//2, SCREEN_H - 30))
            screen.blit(surf, rect)
        else:
            event_message = None

        pygame.display.flip()

if __name__ == "__main__":
    main()
