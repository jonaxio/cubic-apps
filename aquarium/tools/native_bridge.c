/* Desktop LVGL 8.3 probe, not the HoloCubic Lua binding or firmware. */
#include "lvgl.h"

static void flush(lv_disp_drv_t *driver, const lv_area_t *area, lv_color_t *pixels) {
    (void)area; (void)pixels;
    lv_disp_flush_ready(driver);
}

void ocean_init(void) {
    lv_init();
    static lv_color_t pixels[320 * 24];
    static lv_disp_draw_buf_t buffer;
    lv_disp_draw_buf_init(&buffer, pixels, NULL, 320 * 24);
    static lv_disp_drv_t driver;
    lv_disp_drv_init(&driver);
    driver.hor_res = 320; driver.ver_res = 240;
    driver.draw_buf = &buffer; driver.flush_cb = flush;
    lv_disp_drv_register(&driver);
}

lv_obj_t *ocean_create(int gif) {
    return gif ? lv_gif_create(lv_scr_act()) : lv_img_create(lv_scr_act());
}
void ocean_source(lv_obj_t *object, const char *path, int gif) {
    if(gif) lv_gif_set_src(object, path);
    else lv_img_set_src(object, path);
}
int ocean_width(lv_obj_t *object) { return lv_obj_get_width(object); }
int ocean_height(lv_obj_t *object) { return lv_obj_get_height(object); }
void ocean_delete(lv_obj_t *object) { lv_obj_del(object); }
void ocean_refresh(unsigned ms) { lv_tick_inc(ms); lv_timer_handler(); }

/* Open and decode all scanlines through LVGL's own JPEG decoder. */
int ocean_decode(const char *path) {
    lv_img_decoder_dsc_t d;
    if(lv_img_decoder_open(&d, path, lv_color_black(), 0) != LV_RES_OK) return 0;
    int ok = d.header.w == 320 && d.header.h == 240;
    lv_color_t line[320];
    for(int y = 0; ok && y < 240; y++)
        ok = lv_img_decoder_read_line(&d, 0, y, 320, (uint8_t *)line) == LV_RES_OK;
    lv_img_decoder_close(&d);
    return ok;
}
