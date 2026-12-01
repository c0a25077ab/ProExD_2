import os
import random
import sys
import pygame as pg
import time
import math

WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRect or 爆弾Rect（Surfaceじゃないよ）
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出し判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出し判定
        tate = False
    return yoko, tate


def game_over(screen:pg.Surface)-> None:
    """
    GameOver画面を表示する。
    引数:screen戻り値:なし
    """
    print("ゲームオーバー")
    gok_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    go_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(go_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    go_img.set_alpha(200) 
    fonto = pg.font.Font(None,80)
    txt = fonto.render("Game Over",True,(255,255,255)) 
    txt_rct = txt.get_rect(center = (WIDTH // 2, HEIGHT // 2))
    go_img.blit(txt, txt_rct)
    gok_rct = gok_img.get_rect(center = (WIDTH // 2 - 190, HEIGHT // 2))  # 文字の左
    go_img.blit(gok_img, gok_rct)
    screen.blit(go_img, [0, 0])

    pg.display.update()
    time.sleep(5)
# def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数:なし
    戻り値:移動のタプルをキー、適切な画像を値とする辞書を返す
    """
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)  # 画像(←)
    kk_img_r = pg.transform.flip(kk_img, True, False)  #右は別の画像

    kk_dict = {
        #kk_img = pg.transform.rotozoom(kk_img, 10, 1.0) 10度
        (0,0): pg.transform.rotozoom(kk_img,0,1.0),  # キー押下なし
        (-5,0): pg.transform.rotozoom(kk_img,0,1.0),  # 左
        (-5,-5): pg.transform.rotozoom(kk_img,-45,1.0),  # 左上
        (0,-5): pg.transform.rotozoom(kk_img_r,90,1.0),  # 上
        (+5,-5): pg.transform.rotozoom(kk_img_r,45,1.0), 
        (+5,0): pg.transform.rotozoom(kk_img_r,0,1.0),  
        (+5,+5): pg.transform.rotozoom(kk_img_r,-45,1.0), 
        (0,+5): pg.transform.rotozoom(kk_img_r,-90,1.0),  
        (-5,+5): pg.transform.rotozoom(kk_img,45,1.0),  
    }
    return kk_dict

def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    引数:爆弾のrect,こうかとんのrect,今の位置をタプルで。
    戻り値:移動位置
    ただし距離が300未満の場合はcurrent_xyを返す
    """
    x=dst.centerx-org.centerx
    y=dst.centery-org.centery
    norm = math.sqrt(x**2+y**2)#差ベクトル
    if norm < 300:#300以下の時はそのまま返す。
        return current_xy
    ruto=math.sqrt(50)
    vx = (x/norm)*ruto#正規化(0~1)×√50
    vy = (y/norm)*ruto
    return vx,vy


def bb_level() -> tuple[list[pg.Surface], list[int]]:
    """
    引数：なし
    戻り値：タプル(爆弾Surfaceのリスト, 加速度のリスト)
    """
    bb_imgs = []

    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))#20*1~10段階
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_imgs,bb_accs=bb_level()
    # bb_img = pg.Surface((20, 20)) 
    bb_img=bb_imgs[0] 
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 赤い円の描画
    bb_img.set_colorkey((0, 0, 0))  # 黒部分の透過
    bb_rct = bb_img.get_rect()  # 爆弾Rectの取得
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾の初期横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾の初期縦座標
    
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        screen.blit(bg_img, [0, 0]) 

        if kk_rct.colliderect(bb_rct):  #ゲームオーバー
            game_over(screen)#演習1関数
            return
            
        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横移動量
                sum_mv[1] += mv[1]  # 縦移動量
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            # 横か縦のどちらかがはみ出ていたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1]) 
        
        kk_imgs=get_kk_imgs()
        kk_img=kk_imgs[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)

        vx,vy=calc_orientation(bb_rct,kk_rct,(vx,vy))#演習4関数
        
        Bomb_level=min(tmr // 500,9)#段階取得
        bb_img=bb_imgs[Bomb_level]
        if bb_rct.size != bb_img.get_size():
            bb_rct.width = bb_img.get_rect().width
            bb_rct.height = bb_img.get_rect().height
        avx = vx * bb_accs[Bomb_level]
        avy = vy * bb_accs[Bomb_level]
        bb_rct.move_ip(avx, avy)

        # bb_rct.move_ip(vx, vy)  # 爆弾の移動
        yoko, tate = check_bound(bb_rct)
        if not yoko:  
            vx *= -1  
        if not tate:  
            vy *= -1  
        
        screen.blit(bb_img, bb_rct)  # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()