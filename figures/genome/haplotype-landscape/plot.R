# Two-haplotype structural landscape (house style).
# Panel a: paired chromosome tracks. Panel b: one-chromosome zoom with clipped SYN ribbons.
# Reads data.csv only. Run from this directory.
source("../../../styles/r/theme_house.R")
library(ggplot2)

# 可调参数 -----------------------------------------------------------------
show_zoom <- TRUE
zoom_chr <- "Chr07"
zoom_lo_mb <- 8
zoom_hi_mb <- 13
focus_inv <- "INV-01"

set.seed(1)
footnote <- "Simulated data; not biological results"
hp <- pv_palette("house")
grey <- pv_palette("house_grey")
hp[["orange"]] <- pv_palette("chrom12")[[8]]
font_family <- house_family()

COL_RG <- hp[["orange"]]
COL_INV <- hp[["purple"]]
COL_CEN_A <- grey[["text"]]
COL_CEN_B <- hp[["gold"]]
COL_GAP <- hp[["red"]]
COL_END <- grey[["dark"]]
COL_END_LOW <- hp[["red"]]
COL_GRID <- grey[["light"]]
COL_AXIS <- grey[["dark"]]
COL_TEXT <- "#1A1A1A"
COL_BOX <- grey[["dark"]]
COL_SYN <- "#DEE4F0"
COL_SYN_EDGE <- hp[["blue"]]
COL_TE_STOPS <- c("#F7FBFF", "#8EBDDA", hp[["sky"]], hp[["blue"]], "#0E3A5C")
COL_GENE_STOPS <- unname(pv_palette("house_warm"))

df <- utils::read.csv("data.csv", stringsAsFactors = FALSE, na.strings = "")
need <- c("record", "hap", "chrom", "start", "end", "start2", "end2", "value", "value2", "label")
miss <- setdiff(need, names(df))
if (length(miss) > 0L) stop("data.csv missing columns: ", paste(miss, collapse = ", "))

chrom <- df[df$record == "chrom", , drop = FALSE]
windows <- df[df$record == "window", , drop = FALSE]
rgene <- df[df$record == "rgene", , drop = FALSE]
inv <- df[df$record == "inv", , drop = FALSE]
syn <- df[df$record == "syn", , drop = FALSE]
gaps <- df[df$record == "gap", , drop = FALSE]
dir_tab <- df[df$record == "dir", , drop = FALSE]
note <- df[df$record == "note", , drop = FALSE]
if (nrow(chrom) < 2L || nrow(windows) < 1L) stop("data.csv needs chrom and window rows")
if (nrow(note) != 1L) stop("data.csv needs one note row")

chr_levels <- sort(unique(chrom$chrom))
n_chr <- length(chr_levels)
gene_max <- 30
xmax_bp <- 40e6
zoom_lo <- zoom_lo_mb * 1e6
zoom_hi <- zoom_hi_mb * 1e6
inv_focus <- inv[inv$label == focus_inv, , drop = FALSE]
if (nrow(inv_focus) != 1L) stop("Expected one focus inversion row")

clip_linear_interval <- function(a, b, lo, hi) {
  if (a == b) {
    if (a < lo || a > hi) return(c(NA_real_, NA_real_))
    return(c(0, 1))
  }
  t1 <- (lo - a) / (b - a)
  t2 <- (hi - a) / (b - a)
  c(max(0, min(t1, t2)), min(1, max(t1, t2)))
}

clip_syn_shared_t <- function(rs, re, qs, qe, r0, r1, q0, q1) {
  tr <- clip_linear_interval(rs, re, r0, r1)
  tq <- clip_linear_interval(qs, qe, q0, q1)
  if (any(!is.finite(tr)) || any(!is.finite(tq))) return(NULL)
  t0 <- max(tr[[1L]], tq[[1L]])
  t1 <- min(tr[[2L]], tq[[2L]])
  if (!(t1 > t0)) return(NULL)
  list(
    ref_a = rs + t0 * (re - rs),
    ref_b = rs + t1 * (re - rs),
    qry_a = qs + t0 * (qe - qs),
    qry_b = qs + t1 * (qe - qs)
  )
}

syn_zoom <- syn[syn$chrom == zoom_chr, , drop = FALSE]
syn_zoom_clip <- list()
if (isTRUE(show_zoom) && nrow(syn_zoom) > 0L) {
  for (i in seq_len(nrow(syn_zoom))) {
    clipped <- clip_syn_shared_t(
      syn_zoom$start[[i]], syn_zoom$end[[i]],
      syn_zoom$start2[[i]], syn_zoom$end2[[i]],
      zoom_lo, zoom_hi, zoom_lo, zoom_hi
    )
    if (!is.null(clipped)) syn_zoom_clip[[length(syn_zoom_clip) + 1L]] <- clipped
  }
}

PAGE_W <- 181
PAGE_H <- 181

hex_to_rgb <- function(hex) {
  hex <- sub("^#", "", hex)
  c(strtoi(substr(hex, 1, 2), 16L),
    strtoi(substr(hex, 3, 4), 16L),
    strtoi(substr(hex, 5, 6), 16L))
}
rgb_to_hex <- function(rgb) {
  sprintf("#%02X%02X%02X", as.integer(round(rgb[[1L]])),
          as.integer(round(rgb[[2L]])), as.integer(round(rgb[[3L]])))
}
ramp_colour <- function(val, vmax, stops_hex) {
  val <- max(0, min(vmax, val))
  n <- length(stops_hex)
  stops <- seq(0, vmax, length.out = n)
  i <- max(1L, min(n - 1L, findInterval(val, stops, rightmost.closed = TRUE)))
  t <- if (stops[[i + 1L]] == stops[[i]]) 0 else (val - stops[[i]]) / (stops[[i + 1L]] - stops[[i]])
  a <- hex_to_rgb(stops_hex[[i]])
  b <- hex_to_rgb(stops_hex[[i + 1L]])
  rgb_to_hex(a + t * (b - a))
}
te_colour <- function(pct) ramp_colour(pct, 100, COL_TE_STOPS)
gene_colour <- function(count) ramp_colour(count, gene_max, COL_GENE_STOPS)

text_width_mm <- function(txt, fontsize, face = "plain") {
  grob <- grid::textGrob(
    txt, gp = grid::gpar(fontsize = fontsize, fontface = face, fontfamily = font_family)
  )
  grid::convertWidth(grid::grobWidth(grob), "mm", valueOnly = TRUE)
}

draw_text <- function(txt, x, y, just = c("left", "center"), fontsize = 7,
                      face = "plain", col = COL_TEXT) {
  if (fontsize < 6) stop("House style text must be at least 6 pt")
  grid::grid.text(
    txt, x = grid::unit(x, "mm"), y = grid::unit(y, "mm"), just = just,
    gp = grid::gpar(fontsize = fontsize, fontface = face, col = col, fontfamily = font_family)
  )
}

draw_dot <- function(x, y, d, fill) {
  grid::grid.circle(
    x = grid::unit(x, "mm"), y = grid::unit(y, "mm"),
    r = grid::unit(d / 2, "mm"),
    gp = grid::gpar(fill = fill, col = fill, lwd = 0.2)
  )
}

draw_ribbon <- function(x_left, y_l0, y_l1, x_right, y_r0, y_r1) {
  grid::grid.polygon(
    x = grid::unit(c(x_left, x_left, x_right, x_right), "mm"),
    y = grid::unit(c(y_l0, y_l1, y_r1, y_r0), "mm"),
    gp = grid::gpar(fill = COL_SYN, col = COL_SYN_EDGE, lwd = 0.15)
  )
}

draw_colorbar <- function(x, y, w, h, vmax, colour_fun, ticks, title) {
  n_cb <- 40L
  for (k in seq_len(n_cb)) {
    val <- (k - 0.5) / n_cb * vmax
    grid::grid.rect(
      x = grid::unit(x + (k - 1L) * w / n_cb, "mm"),
      y = grid::unit(y, "mm"),
      width = grid::unit(w / n_cb + 0.02, "mm"),
      height = grid::unit(h, "mm"),
      just = c("left", "center"),
      gp = grid::gpar(fill = colour_fun(val), col = NA)
    )
  }
  grid::grid.rect(
    x = grid::unit(x, "mm"), y = grid::unit(y, "mm"),
    width = grid::unit(w, "mm"), height = grid::unit(h, "mm"),
    just = c("left", "center"),
    gp = grid::gpar(fill = NA, col = COL_AXIS, lwd = 0.4)
  )
  for (tick in ticks) {
    tx <- x + tick / vmax * w
    grid::grid.lines(
      x = grid::unit(c(tx, tx), "mm"),
      y = grid::unit(c(y + h / 2, y + h / 2 + 0.5), "mm"),
      gp = grid::gpar(col = COL_AXIS, lwd = 0.4)
    )
    lab <- if (abs(tick - round(tick)) < 1e-9) as.character(as.integer(round(tick))) else sprintf("%.1f", tick)
    draw_text(lab, tx, y + 2.15, just = c("center", "center"), fontsize = 6)
  }
  draw_text(title, x + w + 3.4, y, fontsize = 7)
}

draw_fig <- function() {
  grid::grid.newpage()
  grid::pushViewport(grid::viewport(
    x = grid::unit(0, "mm"), y = grid::unit(0, "mm"),
    width = grid::unit(PAGE_W, "mm"), height = grid::unit(PAGE_H, "mm"),
    just = c("left", "bottom"),
    gp = grid::gpar(fontfamily = font_family, col = COL_TEXT, fill = NA)
  ))
  grid::grid.rect(gp = grid::gpar(fill = "white", col = NA))

  title <- "Structural landscape of two haplotypes"
  draw_text(title, 5.4, PAGE_H - 4.2, fontsize = 8, face = "bold")
  if (text_width_mm(title, 8, "bold") > 168) stop("Title is too wide")

  ly1 <- PAGE_H - 9.4
  ly2 <- PAGE_H - 14.2
  ly3 <- PAGE_H - 18.8
  ly4 <- PAGE_H - 23.2
  draw_text("HapA left / HapB right", 5.4, ly1, fontsize = 7)
  draw_colorbar(40.0, ly1, 20.0, 2.0, 100, te_colour, c(0, 50, 100), "TE %")
  draw_colorbar(96.0, ly1, 18.0, 2.0, gene_max, gene_colour, c(0, 15, 30), "Gene count")
  if (40.0 + 20.0 + 3.4 + text_width_mm("TE %", 7) > 96.0 - 1.0) {
    stop("TE colour legend overlaps the gene colour legend")
  }
  if (96.0 + 18.0 + 3.4 + text_width_mm("Gene count", 7) > PAGE_W - 1.5) {
    stop("Gene colour legend clips right")
  }

  grid::grid.lines(
    x = grid::unit(c(5.4, 7.6), "mm"), y = grid::unit(c(ly2, ly2), "mm"),
    gp = grid::gpar(col = COL_RG, lwd = 1.3)
  )
  draw_text("R-gene locus", 8.2, ly2, fontsize = 7)
  inv_leg_x <- 8.2 + text_width_mm("R-gene locus", 7) + 7.0
  grid::grid.lines(
    x = grid::unit(c(inv_leg_x, inv_leg_x), "mm"),
    y = grid::unit(c(ly2 - 1.4, ly2 + 1.4), "mm"),
    gp = grid::gpar(col = COL_INV, lwd = 1.4)
  )
  draw_text("Inversion candidate", inv_leg_x + 1.5, ly2, fontsize = 7)
  syn_leg_x <- inv_leg_x + 1.5 + text_width_mm("Inversion candidate", 7) + 5.5
  grid::grid.rect(
    x = grid::unit(syn_leg_x, "mm"), y = grid::unit(ly2, "mm"),
    width = grid::unit(4.0, "mm"), height = grid::unit(1.9, "mm"),
    just = c("left", "center"),
    gp = grid::gpar(fill = COL_SYN, col = COL_SYN_EDGE, lwd = 0.3)
  )
  draw_text("SYN block", syn_leg_x + 4.6, ly2, fontsize = 7)
  if (syn_leg_x + 4.6 + text_width_mm("SYN block", 7) > PAGE_W - 1.5) stop("SYN legend clips right")

  x_leg <- 5.4
  grid::grid.lines(
    x = grid::unit(c(x_leg, x_leg + 2.1), "mm"), y = grid::unit(c(ly3, ly3), "mm"),
    gp = grid::gpar(col = COL_CEN_A, lwd = 1.3)
  )
  draw_text("Centromere candidate A", x_leg + 2.6, ly3, fontsize = 6.5)
  x_leg <- x_leg + 2.6 + text_width_mm("Centromere candidate A", 6.5) + 3.0
  draw_dot(x_leg + 0.5, ly3, 0.9, COL_CEN_B)
  draw_text("Centromere candidate B", x_leg + 1.5, ly3, fontsize = 6.5)
  x_leg <- x_leg + 1.5 + text_width_mm("Centromere candidate B", 6.5) + 3.0
  grid::grid.lines(
    x = grid::unit(c(x_leg, x_leg + 3.0), "mm"), y = grid::unit(c(ly3, ly3), "mm"),
    gp = grid::gpar(col = COL_GAP, lwd = 1.4)
  )
  draw_text("assembly gap", x_leg + 3.5, ly3, fontsize = 6.5)
  x_leg <- x_leg + 3.5 + text_width_mm("assembly gap", 6.5) + 3.0
  grid::grid.rect(
    x = grid::unit(x_leg, "mm"), y = grid::unit(ly3, "mm"),
    width = grid::unit(2.1, "mm"), height = grid::unit(1.0, "mm"),
    just = c("left", "center"), gp = grid::gpar(fill = COL_END, col = NA)
  )
  draw_text("chromosome end", x_leg + 2.6, ly3, fontsize = 6.5)
  x_leg <- x_leg + 2.6 + text_width_mm("chromosome end", 6.5) + 3.0
  grid::grid.rect(
    x = grid::unit(x_leg, "mm"), y = grid::unit(ly3, "mm"),
    width = grid::unit(2.1, "mm"), height = grid::unit(1.0, "mm"),
    just = c("left", "center"), gp = grid::gpar(fill = COL_END_LOW, col = NA)
  )
  draw_text("Low end-repeat window", x_leg + 2.6, ly3, fontsize = 6.5)
  if (x_leg + 2.6 + text_width_mm("Low end-repeat window", 6.5) > PAGE_W - 1.5) {
    stop("Centromere legend clips right")
  }

  track_note <- "pair tracks, outside to inside: R-gene | INV | gene | TE | SYN | TE | gene | INV | R-gene"
  draw_text(track_note, 5.4, ly4, fontsize = 6.5)
  mini_x <- 146.5
  mini_w <- c(1.0, 0.75, 1.3, 1.5, 2.2, 1.5, 1.3, 0.75, 1.0)
  mini_fill <- c(COL_RG, COL_INV, COL_GENE_STOPS[[3]], COL_TE_STOPS[[3]], COL_SYN,
                 COL_TE_STOPS[[3]], COL_GENE_STOPS[[3]], COL_INV, COL_RG)
  mx <- mini_x
  for (k in seq_along(mini_w)) {
    grid::grid.rect(
      x = grid::unit(mx, "mm"), y = grid::unit(ly4, "mm"),
      width = grid::unit(mini_w[[k]], "mm"), height = grid::unit(1.5, "mm"),
      just = c("left", "center"), gp = grid::gpar(fill = mini_fill[[k]], col = NA)
    )
    mx <- mx + mini_w[[k]] + 0.12
  }
  if (5.4 + text_width_mm(track_note, 6.5) > mini_x - 1.2) {
    stop("Track note overlaps the miniature track key")
  }

  draw_text("a", 2.6, PAGE_H - 25.4, fontsize = 10, face = "bold")
  draw_text("Chromosomes 01-12", 7.2, PAGE_H - 25.4, fontsize = 8)

  a_x0 <- 20.2
  a_x1 <- 177.6
  a_top <- 149.8
  a_h <- 78.0
  a_bot <- a_top - a_h
  y_bp <- function(bp) a_top - (bp / xmax_bp) * a_h
  pitch <- (a_x1 - a_x0) / n_chr
  nlr_w <- 0.58
  inv_w <- 0.38
  gene_w <- 1.00
  te_w <- 1.38
  syn_gap <- 3.05
  pair_w <- 2 * (nlr_w + inv_w + gene_w + te_w) + syn_gap
  if (pair_w > pitch) stop("pair_w exceeds pitch")
  mark_w <- 0.46
  cap_h <- 0.50

  grid::grid.lines(
    x = grid::unit(c(12.0, 12.0), "mm"), y = grid::unit(c(a_bot, a_top), "mm"),
    gp = grid::gpar(col = COL_AXIS, lwd = 0.6)
  )
  for (mb in c(0, 10, 20, 30, 40)) {
    yy <- y_bp(mb * 1e6)
    grid::grid.lines(
      x = grid::unit(c(a_x0 - 0.5, a_x1), "mm"), y = grid::unit(c(yy, yy), "mm"),
      gp = grid::gpar(col = COL_GRID, lwd = 0.4)
    )
    grid::grid.lines(
      x = grid::unit(c(12.0, 12.8), "mm"), y = grid::unit(c(yy, yy), "mm"),
      gp = grid::gpar(col = COL_AXIS, lwd = 0.5)
    )
    draw_text(as.character(mb), 11.6, yy, just = c("right", "center"), fontsize = 7)
  }
  draw_text("Mb", 11.6, a_top + 3.0, just = c("right", "center"), fontsize = 7)

  for (i in seq_len(n_chr)) {
    chrom_name <- chr_levels[[i]]
    gx <- a_x0 + (i - 0.5) * pitch
    left0 <- gx - pair_w / 2
    h1_nlr_x <- left0
    h1_inv_x <- left0 + nlr_w
    h1_gene_x <- left0 + nlr_w + inv_w
    h1_te_x <- h1_gene_x + gene_w
    syn_x0 <- h1_te_x + te_w
    syn_x1 <- syn_x0 + syn_gap
    h2_te_x <- syn_x1
    h2_gene_x <- h2_te_x + te_w
    h2_inv_x <- h2_gene_x + gene_w
    h2_nlr_x <- h2_inv_x + inv_w
    chr_lab <- sub("^Chr", "", chrom_name)
    if (chrom_name == zoom_chr) {
      draw_text(chr_lab, gx, a_top + 3.0, just = c("center", "center"),
                fontsize = 7, face = "bold", col = COL_INV)
    } else {
      draw_text(chr_lab, gx, a_top + 3.0, just = c("center", "center"), fontsize = 6.5)
    }

    syn_chr <- syn[syn$chrom == chrom_name, , drop = FALSE]
    if (nrow(syn_chr) > 0L) {
      for (k in seq_len(nrow(syn_chr))) {
        draw_ribbon(
          syn_x0, y_bp(syn_chr$start[[k]]), y_bp(syn_chr$end[[k]]),
          syn_x1, y_bp(syn_chr$start2[[k]]), y_bp(syn_chr$end2[[k]])
        )
      }
    }

    for (hap in c("HapA", "HapB")) {
      rec <- chrom[chrom$hap == hap & chrom$chrom == chrom_name, , drop = FALSE]
      if (nrow(rec) != 1L) stop("Expected one chrom row for ", hap, " ", chrom_name)
      te_x <- if (hap == "HapA") h1_te_x else h2_te_x
      gene_x <- if (hap == "HapA") h1_gene_x else h2_gene_x
      inv_x0 <- if (hap == "HapA") h1_inv_x else h2_inv_x
      nlr_x0 <- if (hap == "HapA") h1_nlr_x else h2_nlr_x
      y0 <- y_bp(0)
      y1 <- y_bp(rec$end)
      win <- windows[windows$hap == hap & windows$chrom == chrom_name, , drop = FALSE]
      win <- win[order(win$start), ]
      for (w in seq_len(nrow(win))) {
        ya <- y_bp(win$start[[w]] - 1L)
        yb <- y_bp(win$end[[w]])
        grid::grid.rect(
          x = grid::unit(te_x, "mm"), y = grid::unit(yb, "mm"),
          width = grid::unit(te_w, "mm"), height = grid::unit(ya - yb, "mm"),
          just = c("left", "bottom"),
          gp = grid::gpar(fill = te_colour(win$value[[w]]), col = NA)
        )
        grid::grid.rect(
          x = grid::unit(gene_x, "mm"), y = grid::unit(yb, "mm"),
          width = grid::unit(gene_w, "mm"), height = grid::unit(ya - yb, "mm"),
          just = c("left", "bottom"),
          gp = grid::gpar(fill = gene_colour(win$value2[[w]]), col = NA)
        )
      }

      left_low <- isTRUE(rec$value == 1)
      right_low <- isTRUE(rec$value2 == 1)
      grid::grid.rect(
        x = grid::unit(te_x, "mm"), y = grid::unit(y0, "mm"),
        width = grid::unit(te_w, "mm"),
        height = grid::unit(if (left_low) 0.95 else cap_h, "mm"),
        just = c("left", "bottom"),
        gp = grid::gpar(fill = if (left_low) COL_END_LOW else COL_END, col = NA)
      )
      grid::grid.rect(
        x = grid::unit(te_x, "mm"), y = grid::unit(y1, "mm"),
        width = grid::unit(te_w, "mm"),
        height = grid::unit(if (right_low) 0.95 else cap_h, "mm"),
        just = c("left", "top"),
        gp = grid::gpar(fill = if (right_low) COL_END_LOW else COL_END, col = NA)
      )

      inv_chr <- inv[inv$chrom == chrom_name, , drop = FALSE]
      if (nrow(inv_chr) > 0L) {
        for (k in seq_len(nrow(inv_chr))) {
          st <- if (hap == "HapA") inv_chr$start[[k]] else inv_chr$start2[[k]]
          en <- if (hap == "HapA") inv_chr$end[[k]] else inv_chr$end2[[k]]
          ya <- y_bp(st - 1L)
          yb <- y_bp(en)
          grid::grid.rect(
            x = grid::unit(inv_x0 + 0.04, "mm"), y = grid::unit(yb, "mm"),
            width = grid::unit(inv_w - 0.08, "mm"),
            height = grid::unit(ya - yb, "mm"),
            just = c("left", "bottom"),
            gp = grid::gpar(fill = COL_INV, col = NA)
          )
        }
      }

      rg_chr <- rgene[rgene$hap == hap & rgene$chrom == chrom_name, , drop = FALSE]
      if (nrow(rg_chr) > 0L) {
        for (k in seq_len(nrow(rg_chr))) {
          yy <- y_bp(rg_chr$start[[k]])
          grid::grid.lines(
            x = grid::unit(c(nlr_x0 + 0.04, nlr_x0 + nlr_w - 0.04), "mm"),
            y = grid::unit(c(yy, yy), "mm"),
            gp = grid::gpar(col = COL_RG, lwd = 0.45)
          )
        }
      }

      y_ca <- y_bp(rec$start2)
      y_cb <- y_bp(rec$end2)
      if (hap == "HapA") {
        ca_cx <- te_x + te_w - 0.30
        cb_cx <- te_x + te_w - 0.30 - 0.52
      } else {
        ca_cx <- te_x + 0.30
        cb_cx <- te_x + 0.30 + 0.52
      }
      grid::grid.lines(
        x = grid::unit(c(ca_cx - mark_w / 2, ca_cx + mark_w / 2), "mm"),
        y = grid::unit(c(y_ca, y_ca), "mm"),
        gp = grid::gpar(col = COL_CEN_A, lwd = 1.1)
      )
      draw_dot(cb_cx, y_cb, mark_w, COL_CEN_B)

      gap_hit <- gaps[gaps$hap == hap & gaps$chrom == chrom_name, , drop = FALSE]
      if (nrow(gap_hit) == 1L) {
        gy <- y_bp(gap_hit$start)
        grid::grid.lines(
          x = grid::unit(c(te_x - 0.10, te_x + te_w + 0.10), "mm"),
          y = grid::unit(c(gy, gy), "mm"),
          gp = grid::gpar(col = COL_GAP, lwd = 1.0)
        )
      }
    }

    if (isTRUE(show_zoom) && chrom_name == zoom_chr) {
      rec1 <- chrom[chrom$hap == "HapA" & chrom$chrom == zoom_chr, , drop = FALSE]
      rec2 <- chrom[chrom$hap == "HapB" & chrom$chrom == zoom_chr, , drop = FALSE]
      if (rec1$end < zoom_hi || rec2$end < zoom_hi) stop("Zoom chromosome is shorter than the local window")
      bx0 <- h1_nlr_x - 0.20
      bx1 <- h2_nlr_x + nlr_w + 0.20
      by1 <- y_bp(zoom_lo)
      by0 <- y_bp(zoom_hi)
      grid::grid.rect(
        x = grid::unit(bx0, "mm"), y = grid::unit(by0, "mm"),
        width = grid::unit(bx1 - bx0, "mm"),
        height = grid::unit(by1 - by0, "mm"),
        just = c("left", "bottom"),
        gp = grid::gpar(fill = NA, col = COL_BOX, lwd = 0.7)
      )
    }
  }

  if (isTRUE(show_zoom)) {
    b_head <- 68.6
    draw_text("b", 2.6, b_head, fontsize = 10, face = "bold")
    b_title <- sprintf("%s candidate %s, %.0f-%.0f Mb", zoom_chr, focus_inv, zoom_lo_mb, zoom_hi_mb)
    draw_text(b_title, 7.2, b_head, fontsize = 8)

    b_x0 <- 22.0
    b_x1 <- 176.4
    bmap <- function(bp) b_x0 + ((bp / 1e6 - zoom_lo_mb) / (zoom_hi_mb - zoom_lo_mb)) * (b_x1 - b_x0)
    local_te <- windows[windows$chrom == zoom_chr & windows$end >= zoom_lo & windows$start <= zoom_hi, ]
    local_rg <- rgene[rgene$chrom == zoom_chr & rgene$start >= zoom_lo & rgene$start <= zoom_hi, ]

    draw_hap_local <- function(hap, y_base, y_top, marks_above = TRUE) {
      rec_inv_start <- if (hap == "HapA") inv_focus$start else inv_focus$start2
      rec_inv_end <- if (hap == "HapA") inv_focus$end else inv_focus$end2
      rec_inv_len <- rec_inv_end - rec_inv_start + 1L
      n_rg_inv <- sum(local_rg$hap == hap & local_rg$start >= rec_inv_start & local_rg$start <= rec_inv_end)
      track_h <- y_top - y_base
      draw_text(hap, 4.6, (y_base + y_top) / 2, fontsize = 7, face = "bold")
      draw_text("TE %", 12.2, y_top - 0.2, fontsize = 6.5)
      draw_text("100", 20.8, y_top, just = c("right", "center"), fontsize = 6)
      draw_text("0", 20.8, y_base, just = c("right", "center"), fontsize = 6)
      grid::grid.lines(
        x = grid::unit(c(b_x0, b_x0), "mm"), y = grid::unit(c(y_base, y_top), "mm"),
        gp = grid::gpar(col = COL_AXIS, lwd = 0.5)
      )
      grid::grid.lines(
        x = grid::unit(c(b_x0, b_x1), "mm"), y = grid::unit(c(y_base, y_base), "mm"),
        gp = grid::gpar(col = COL_AXIS, lwd = 0.5)
      )
      win <- local_te[local_te$hap == hap, , drop = FALSE]
      win <- win[order(win$start), ]
      gene_h <- 1.20
      for (w in seq_len(nrow(win))) {
        x0 <- bmap(max(win$start[[w]] - 1L, zoom_lo))
        x1 <- bmap(min(win$end[[w]], zoom_hi))
        if (x1 <= x0) next
        hh <- track_h * win$value[[w]] / 100
        grid::grid.rect(
          x = grid::unit(x0, "mm"), y = grid::unit(y_base, "mm"),
          width = grid::unit(x1 - x0, "mm"), height = grid::unit(hh, "mm"),
          just = c("left", "bottom"),
          gp = grid::gpar(fill = te_colour(win$value[[w]]), col = NA)
        )
        gene_y <- if (marks_above) y_top + 0.12 else y_base - gene_h - 0.12
        grid::grid.rect(
          x = grid::unit(x0, "mm"), y = grid::unit(gene_y, "mm"),
          width = grid::unit(x1 - x0, "mm"), height = grid::unit(gene_h, "mm"),
          just = c("left", "bottom"),
          gp = grid::gpar(fill = gene_colour(win$value2[[w]]), col = NA)
        )
      }
      if (marks_above) {
        nlr_y0 <- y_top + gene_h + 0.30
        nlr_y1 <- nlr_y0 + 1.05
      } else {
        nlr_y1 <- y_base - gene_h - 0.30
        nlr_y0 <- nlr_y1 - 1.05
      }
      rg_chr <- local_rg[local_rg$hap == hap, , drop = FALSE]
      if (nrow(rg_chr) > 0L) {
        for (k in seq_len(nrow(rg_chr))) {
          xx <- bmap(rg_chr$start[[k]])
          grid::grid.lines(
            x = grid::unit(c(xx, xx), "mm"), y = grid::unit(c(nlr_y0, nlr_y1), "mm"),
            gp = grid::gpar(col = COL_RG, lwd = 0.7)
          )
        }
      }
      xa <- bmap(rec_inv_start)
      xb <- bmap(rec_inv_end)
      if (marks_above) {
        br_y <- nlr_y1 + 0.65
        lab_y <- br_y + 1.25
        br_foot <- br_y - 0.55
      } else {
        br_y <- nlr_y0 - 0.65
        lab_y <- br_y - 1.25
        br_foot <- br_y + 0.55
      }
      grid::grid.lines(
        x = grid::unit(c(xa, xa, xb, xb), "mm"),
        y = grid::unit(c(br_foot, br_y, br_y, br_foot), "mm"),
        gp = grid::gpar(col = COL_INV, lwd = 0.9)
      )
      span_lab <- sprintf("%.3f Mb  |  %d R-gene loci", rec_inv_len / 1e6, n_rg_inv)
      lab_w <- text_width_mm(span_lab, 6.5)
      lab_x <- (xa + xb) / 2
      if ((lab_x - lab_w / 2) < b_x0 || (lab_x + lab_w / 2) > b_x1) {
        stop("Inversion span label leaves the panel b window")
      }
      draw_text(span_lab, lab_x, lab_y, just = c("center", "center"), fontsize = 6.5, col = COL_INV)
      nlr_y1
    }

    draw_hap_local("HapA", 54.6, 60.0, TRUE)
    syn_top <- 52.8
    syn_bot <- 45.0
    if (length(syn_zoom_clip) > 0L) {
      for (rec in syn_zoom_clip) {
        grid::grid.polygon(
          x = grid::unit(c(bmap(rec$ref_a), bmap(rec$ref_b), bmap(rec$qry_b), bmap(rec$qry_a)), "mm"),
          y = grid::unit(c(syn_top, syn_top, syn_bot, syn_bot), "mm"),
          gp = grid::gpar(fill = COL_SYN, col = COL_SYN_EDGE, lwd = 0.2)
        )
      }
    }
    draw_hap_local("HapB", 37.4, 42.8, FALSE)

    ax_y <- 30.6
    grid::grid.lines(
      x = grid::unit(c(b_x0, b_x1), "mm"), y = grid::unit(c(ax_y, ax_y), "mm"),
      gp = grid::gpar(col = COL_AXIS, lwd = 0.6)
    )
    for (mb in seq.int(as.integer(zoom_lo_mb), as.integer(zoom_hi_mb))) {
      xx <- bmap(mb * 1e6)
      grid::grid.lines(
        x = grid::unit(c(xx, xx), "mm"), y = grid::unit(c(ax_y, ax_y - 0.9), "mm"),
        gp = grid::gpar(col = COL_AXIS, lwd = 0.5)
      )
      draw_text(as.character(mb), xx, ax_y - 2.0, just = c("center", "center"), fontsize = 7)
    }
    draw_text(sprintf("%s position in each haplotype (Mb)", zoom_chr),
              (b_x0 + b_x1) / 2, ax_y - 4.4, just = c("center", "center"), fontsize = 8)

    dir_y <- 18.8
    draw_text("same-alignment reverse / aligned", 5.4, dir_y + 3.0, fontsize = 6.5)
    bar_w <- 26.0
    for (k in seq_len(nrow(dir_tab))) {
      bx <- 56.0 + (k - 1L) * 36.0
      frac <- if (dir_tab$value2[[k]] > 0) dir_tab$value[[k]] / dir_tab$value2[[k]] else 0
      grid::grid.rect(
        x = grid::unit(bx, "mm"), y = grid::unit(dir_y, "mm"),
        width = grid::unit(bar_w, "mm"), height = grid::unit(2.0, "mm"),
        just = c("left", "center"),
        gp = grid::gpar(fill = grey[["light"]], col = COL_AXIS, lwd = 0.3)
      )
      if (frac > 0) {
        grid::grid.rect(
          x = grid::unit(bx, "mm"), y = grid::unit(dir_y, "mm"),
          width = grid::unit(bar_w * frac, "mm"), height = grid::unit(2.0, "mm"),
          just = c("left", "center"),
          gp = grid::gpar(fill = COL_INV, col = NA)
        )
      }
      draw_text(dir_tab$label[[k]], bx, dir_y + 2.3, fontsize = 6)
      draw_text(sprintf("%d/%d", as.integer(dir_tab$value[[k]]), as.integer(dir_tab$value2[[k]])),
                bx + bar_w / 2, dir_y - 2.2, just = c("center", "center"), fontsize = 6.5)
    }
    draw_text("synthetic counts; not a coverage track", 5.4, dir_y - 2.2, fontsize = 6)
    cap <- sprintf(
      "%s  %s aligned / HapA span = %.1f%%; different denominator.",
      footnote, focus_inv, 100 * note$value / (inv_focus$end - inv_focus$start + 1L)
    )
    draw_text(cap, 5.4, 8.6, fontsize = 6, col = grey[["mid"]])
    if (5.4 + text_width_mm(cap, 6) > PAGE_W - 1.5) stop("Caption clips right")
  }

  grid::popViewport()
}

# Draw on the house content canvas, then export 183 x 183 mm (cells 4x4).
# cairo_pdf keeps Arial; the default pdf() device used by grid.grabExpr does not.
# Relative scratch directory only.
tmp_root <- "scratch"
if (!dir.exists(tmp_root)) dir.create(tmp_root)
Sys.setenv(TMPDIR = tmp_root, TMP = tmp_root, TEMP = tmp_root)
grab_cairo <- function(width, height) {
  grDevices::cairo_pdf(
    filename = file.path(tmp_root, "haplotype_landscape_grab.pdf"),
    width = width, height = height, family = font_family, bg = "white"
  )
}
fig_grob <- grid::grid.grabExpr(
  draw_fig(),
  width = PAGE_W / 25.4,
  height = PAGE_H / 25.4,
  device = grab_cairo
)
pv_save_house(fig_grob, "figure", cells = "4x4")
message("wrote preview.png")
