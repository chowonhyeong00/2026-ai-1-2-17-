
import pygame,random
pygame.init()
W,H=540,960
screen=pygame.display.set_mode((W,H))
pygame.display.set_caption('Super Star Ultimate V4')
clock=pygame.time.Clock()
font=pygame.font.SysFont(None,32)
big=pygame.font.SysFont(None,64)
WHITE=(255,255,255);BLACK=(15,15,25);GREEN=(0,220,0);RED=(255,80,80);BLUE=(90,180,255);YELLOW=(255,220,0);PURPLE=(180,0,255)
BUFFS=['DAMAGE BOOST','DOUBLE SHOT','RAPID ROCKET','LASER SYSTEM','MAX HP','ATTACK SPEED','SHIELD MODULE']

def reset():
    global player,hp,max_hp,score,stage,target,boss,boss_hp,boss_xdir,enemies,bullets,enemy_bullets,boss_bullets
    global dmg_lvl,double_lvl,rocket_lvl,laser_lvl,hp_lvl,atk_lvl,shield_lvl,buff_mode,choices,game_over,charge_start
    player=pygame.Rect(W//2-18,H-140,36,45)
    hp=max_hp=3;score=0;stage=1;target=1000
    boss=False;boss_hp=100;boss_xdir=5
    enemies=[];bullets=[];enemy_bullets=[];boss_bullets=[]
    dmg_lvl=0;double_lvl=0;rocket_lvl=0;laser_lvl=0;hp_lvl=0;atk_lvl=0;shield_lvl=0
    buff_mode=False;choices=[];game_over=False;charge_start=0
reset()
laser_cd=0;shield_cd=0;shield_time=0;rocket_timer=0
restart=pygame.Rect(W//2-110,H//2+80,220,60)
while True:
    clock.tick(60)
    for e in pygame.event.get():
        if e.type==pygame.QUIT: raise SystemExit
        if game_over:
            if e.type==pygame.MOUSEBUTTONDOWN and restart.collidepoint(e.pos):
                reset()
            continue
        if buff_mode and e.type==pygame.KEYDOWN:
            m={pygame.K_1:0,pygame.K_2:1,pygame.K_3:2}
            if e.key in m:
                b=choices[m[e.key]]
                if b=='DAMAGE BOOST': dmg_lvl+=1
                elif b=='DOUBLE SHOT': double_lvl+=1
                elif b=='RAPID ROCKET': rocket_lvl+=1
                elif b=='LASER SYSTEM': laser_lvl+=1
                elif b=='MAX HP': max_hp+=1; hp=max_hp
                elif b=='ATTACK SPEED': atk_lvl+=1
                elif b=='SHIELD MODULE': shield_lvl+=1
                buff_mode=False
            continue
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_SPACE: charge_start=pygame.time.get_ticks()
            if e.key==pygame.K_g and laser_lvl>0 and laser_cd<=0: laser_cd=600
            if e.key==pygame.K_f and shield_lvl>0 and shield_cd<=0:
                shield_time=300+shield_lvl*60
                shield_cd=max(300,1200-shield_lvl*120)
        if e.type==pygame.KEYUP and e.key==pygame.K_SPACE and not buff_mode:
            held=pygame.time.get_ticks()-charge_start
            base=1+dmg_lvl
            dmg=base*2 if held>=500 else base
            shots=1+double_lvl
            for i in range(shots):
                off=(i-(shots-1)/2)*14
                bullets.append([pygame.Rect(player.centerx+off,player.y,6,20),dmg])

    if not game_over and not buff_mode:
        k=pygame.key.get_pressed()
        if k[pygame.K_a]: player.x-=8
        if k[pygame.K_d]: player.x+=8
        if k[pygame.K_w]: player.y-=5
        if k[pygame.K_s]: player.y+=5
        player.clamp_ip(pygame.Rect(0,H//2,W,H//2))

        laser_cd=max(0,laser_cd-1); shield_cd=max(0,shield_cd-1); shield_time=max(0,shield_time-1)

        if not boss and not enemies:
            enemies=[{'r':pygame.Rect(100,120,50,50),'d':4},{'r':pygame.Rect(390,120,50,50),'d':-4}]

        rocket_timer+=1
        if rocket_lvl and rocket_timer>=60:
            for _ in range(rocket_lvl): bullets.append([pygame.Rect(player.centerx,player.y,8,24),5])
            rocket_timer=0

        for b in bullets[:]:
            b[0].y-=12+atk_lvl
            if b[0].bottom<0: bullets.remove(b)

        for en in enemies[:]:
            en['r'].x+=en['d']
            if en['r'].left<20 or en['r'].right>W-20: en['d']*=-1
            if random.randint(0,50)==0: enemy_bullets.append(pygame.Rect(en['r'].centerx,en['r'].bottom,8,12))
            for b in bullets[:]:
                if en['r'].colliderect(b[0]):
                    score+=100
                    enemies.remove(en); bullets.remove(b)
                    break

        for eb in enemy_bullets[:]:
            eb.y+=8
            if eb.colliderect(player):
                if shield_time<=0: hp-=1
                enemy_bullets.remove(eb)
            elif eb.y>H: enemy_bullets.remove(eb)

        if score>=target and not boss:
            boss=True; enemies.clear(); enemy_bullets.clear()

        if boss:
            boss_rect=pygame.Rect(W//2-80+0,60,160,120)
            boss_rect.x += 0
            if 'boss_pos' not in globals(): pass
            if not hasattr(reset,'x'): reset.x=W//2-80
            reset.x += boss_xdir
            if reset.x<20 or reset.x>W-180: boss_xdir*=-1
            boss_rect.x=reset.x
            if pygame.time.get_ticks()%500<20:
                boss_bullets.append([boss_rect.centerx-15,180]); boss_bullets.append([boss_rect.centerx+15,180])
            for bb in boss_bullets[:]:
                bb[1]+=8
                r=pygame.Rect(bb[0],bb[1],10,10)
                if r.colliderect(player):
                    if shield_time<=0: hp-=1
                    boss_bullets.remove(bb)
                elif bb[1]>H: boss_bullets.remove(bb)
            if laser_cd>570:
                boss_hp-=1
            for b in bullets[:]:
                if boss_rect.colliderect(b[0]): boss_hp-=b[1]; bullets.remove(b)
            if boss_hp<=0:
                stage+=1; target+=1000; boss=False; boss_hp=100+stage*20
                choices=random.sample(BUFFS,3); buff_mode=True

        if hp<=0: game_over=True

    screen.fill(BLACK)
    pygame.draw.rect(screen,WHITE,(20,H-95,220,24),2)
    pygame.draw.rect(screen,GREEN,(22,H-93,int((hp/max_hp)*216),20))
    screen.blit(font.render('HP',True,WHITE),(20,H-125))
    sc=font.render(f'SCORE {score}',True,WHITE)
    screen.blit(sc,(W-sc.get_width()-20,H-95))
    screen.blit(font.render(f'STAGE {stage}',True,WHITE),(W//2-50,10))
    plane=[(player.centerx,player.y),(player.left,player.bottom),(player.centerx,player.bottom-8),(player.right,player.bottom)]
    pygame.draw.polygon(screen,BLUE,plane)
    if shield_time>0: pygame.draw.circle(screen,(0,200,255),player.center,30,2)
    for en in enemies: pygame.draw.circle(screen,RED,en['r'].center,25)
    for b in bullets: pygame.draw.rect(screen,YELLOW,b[0])
    for eb in enemy_bullets: pygame.draw.circle(screen,YELLOW,eb.center,5)
    if boss:
        br=pygame.Rect(getattr(reset,'x',W//2-80),60,160,120)
        pygame.draw.circle(screen,PURPLE,br.center,80)
        for bb in boss_bullets: pygame.draw.circle(screen,RED,(int(bb[0]),int(bb[1])),6)
    if laser_cd>570:
        pygame.draw.rect(screen,(0,255,255),(player.centerx-6,0,12,H//2),0)
    if buff_mode:
        screen.blit(big.render('CHOOSE BUFF',True,WHITE),(70,220))
        for i,c in enumerate(choices): screen.blit(font.render(f'{i+1}. {c}',True,WHITE),(90,360+i*50))
    if game_over:
        screen.blit(big.render('GAME OVER',True,RED),(50,260))
        pygame.draw.rect(screen,GREEN,restart)
        screen.blit(font.render('RESTART',True,BLACK),(restart.x+55,restart.y+18))
    pygame.display.flip()
