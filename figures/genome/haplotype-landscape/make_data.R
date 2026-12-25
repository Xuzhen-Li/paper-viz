# Synthetic two-haplotype landscape: 12 chromosomes, 200 kb windows, SYN blocks,
# inversion candidates, R-gene loci, centromere candidates, gaps and end caps.
# Fixed seed. Writes data.csv only.
set.seed(42)

n_chr <- 12L
win <- 250000L
zoom_chr <- 7L

chr_id <- function(i) sprintf("Chr%02d", i)
hap_name <- function(hap) if (hap == 1L) "HapA" else "HapB"

len_a <- as.integer(round(runif(n_chr, 18.4e6, 35.6e6) / win) * win)
len_b <- as.integer(pmax(win * 80L, len_a + as.integer(round(runif(n_chr, -0.8e6, 0.9e6) / win) * win)))
len_a[[zoom_chr]] <- max(len_a[[zoom_chr]], 28000000L)
len_b[[zoom_chr]] <- max(len_b[[zoom_chr]], 27600000L)

rows <- list()
add_row <- function(...) {
  rows[[length(rows) + 1L]] <<- data.frame(..., stringsAsFactors = FALSE)
}

for (hap in 1:2) {
  lens <- if (hap == 1L) len_a else len_b
  for (i in seq_len(n_chr)) {
    cen_frac <- 0.34 + 0.22 * ((i * 3 + hap) %% 7) / 6
    cen_a <- as.integer(round(lens[[i]] * cen_frac))
    cen_b <- cen_a + as.integer(round(runif(1, -180000, 180000)))
    add_row(
      record = "chrom", hap = hap_name(hap), chrom = chr_id(i),
      start = 0L, end = lens[[i]], start2 = cen_a, end2 = cen_b,
      value = as.integer(runif(1) < 0.18), value2 = as.integer(runif(1) < 0.18),
      label = ""
    )
    starts <- seq.int(1L, lens[[i]], by = win)
    ends <- pmin(starts + win - 1L, lens[[i]])
    mid <- (starts + ends) / 2
    dist <- abs(mid - cen_a) / lens[[i]]
    te <- 18 + 62 * exp(-((dist / 0.16)^2)) + runif(length(starts), -8, 10)
    te <- pmin(100, pmax(4, te))
    gene <- 8 + 20 * (1 - exp(-((dist / 0.20)^2))) + runif(length(starts), -2.0, 3.0)
    gene <- pmin(30, pmax(1, gene))
    for (w in seq_along(starts)) {
      add_row(
        record = "window", hap = hap_name(hap), chrom = chr_id(i),
        start = starts[[w]], end = ends[[w]], start2 = NA_integer_, end2 = NA_integer_,
        value = round(te[[w]], 1), value2 = round(gene[[w]], 1),
        label = ""
      )
    }
    n_rg <- sample(10:22, 1L)
    mids <- sort(sample(seq.int(400000L, lens[[i]] - 400000L), n_rg))
    for (m in mids) {
      add_row(
        record = "rgene", hap = hap_name(hap), chrom = chr_id(i),
        start = m, end = m, start2 = NA_integer_, end2 = NA_integer_,
        value = NA_real_, value2 = NA_real_, label = "R-gene locus"
      )
    }
  }
}

# Extra R-gene loci inside the highlighted inversion.
for (m in c(9450000L, 9780000L, 10120000L, 10550000L, 10980000L, 11420000L)) {
  add_row(
    record = "rgene", hap = "HapA", chrom = "Chr07",
    start = m, end = m, start2 = NA_integer_, end2 = NA_integer_,
    value = NA_real_, value2 = NA_real_, label = "R-gene locus"
  )
}
for (m in c(9380000L, 9920000L, 10380000L, 10840000L, 11360000L)) {
  add_row(
    record = "rgene", hap = "HapB", chrom = "Chr07",
    start = m, end = m, start2 = NA_integer_, end2 = NA_integer_,
    value = NA_real_, value2 = NA_real_, label = "R-gene locus"
  )
}

inv <- data.frame(
  id = sprintf("INV-%02d", 1:8),
  chrom = chr_id(c(7L, 2L, 3L, 5L, 6L, 8L, 10L, 12L)),
  a_start = c(9200000L, 4100000L, 12800000L, 2600000L, 15100000L, 7300000L, 5400000L, 18800000L),
  a_end = c(11850000L, 4680000L, 13640000L, 3910000L, 15980000L, 8120000L, 7010000L, 20150000L),
  b_start = c(9050000L, 4020000L, 12650000L, 2480000L, 14920000L, 7180000L, 5280000L, 18640000L),
  b_end = c(11720000L, 4610000L, 13490000L, 3820000L, 15810000L, 8040000L, 6890000L, 19980000L),
  stringsAsFactors = FALSE
)
for (k in seq_len(nrow(inv))) {
  add_row(
    record = "inv", hap = "", chrom = inv$chrom[[k]],
    start = inv$a_start[[k]], end = inv$a_end[[k]],
    start2 = inv$b_start[[k]], end2 = inv$b_end[[k]],
    value = NA_real_, value2 = NA_real_, label = inv$id[[k]]
  )
}

sid <- 1L
for (i in seq_len(n_chr)) {
  n_blk <- sample(7:10, 1L)
  cuts_a <- sort(sample(seq.int(800000L, len_a[[i]] - 800000L), n_blk + 1L))
  shift <- as.integer(round(runif(1, -350000, 350000)))
  for (k in seq_len(n_blk)) {
    a0 <- cuts_a[[k]]
    a1 <- cuts_a[[k + 1L]] - 80000L
    if (a1 - a0 < 400000L) next
    b0 <- max(1L, a0 + shift + as.integer(round(runif(1, -120000, 120000))))
    b1 <- min(len_b[[i]], a1 + shift + as.integer(round(runif(1, -120000, 120000))))
    if (b1 - b0 < 300000L) next
    if (i == zoom_chr && a0 < 13200000L && a1 > 7600000L) next
    add_row(
      record = "syn", hap = "", chrom = chr_id(i),
      start = a0, end = a1, start2 = b0, end2 = b1,
      value = NA_real_, value2 = NA_real_, label = sprintf("SYN-%03d", sid)
    )
    sid <- sid + 1L
  }
}

# Explicit zoom-window ribbons: two collinear flanks and two reversed blocks.
zoom_syn <- data.frame(
  id = c("SYN-Z01", "SYN-Z02", "SYN-Z03", "SYN-Z04"),
  start = c(8120000L, 9280000L, 10480000L, 11920000L),
  end = c(9080000L, 10360000L, 11780000L, 12880000L),
  start2 = c(8080000L, 11640000L, 10320000L, 11860000L),
  end2 = c(9020000L, 10560000L, 9160000L, 12820000L),
  stringsAsFactors = FALSE
)
for (k in seq_len(nrow(zoom_syn))) {
  add_row(
    record = "syn", hap = "", chrom = "Chr07",
    start = zoom_syn$start[[k]], end = zoom_syn$end[[k]],
    start2 = zoom_syn$start2[[k]], end2 = zoom_syn$end2[[k]],
    value = NA_real_, value2 = NA_real_, label = zoom_syn$id[[k]]
  )
}

gaps <- data.frame(
  hap = c("HapA", "HapB", "HapB"),
  chrom = c("Chr04", "Chr09", "Chr11"),
  mid = c(6200000L, 14100000L, 9800000L),
  stringsAsFactors = FALSE
)
for (k in seq_len(nrow(gaps))) {
  add_row(
    record = "gap", hap = gaps$hap[[k]], chrom = gaps$chrom[[k]],
    start = gaps$mid[[k]], end = gaps$mid[[k]],
    start2 = NA_integer_, end2 = NA_integer_,
    value = NA_real_, value2 = NA_real_, label = "assembly gap"
  )
}

dir_rows <- data.frame(
  label = c("left 100 kb", "INV-01 interval", "right 100 kb"),
  value = c(18, 1860, 22),
  value2 = c(240, 2140, 255),
  stringsAsFactors = FALSE
)
for (k in seq_len(nrow(dir_rows))) {
  add_row(
    record = "dir", hap = "", chrom = "Chr07",
    start = NA_integer_, end = NA_integer_,
    start2 = NA_integer_, end2 = NA_integer_,
    value = dir_rows$value[[k]], value2 = dir_rows$value2[[k]],
    label = dir_rows$label[[k]]
  )
}

add_row(
  record = "note", hap = "", chrom = "Chr07",
  start = 8000000L, end = 13000000L,
  start2 = NA_integer_, end2 = NA_integer_,
  value = 1980000, value2 = NA_real_, label = "INV-01"
)

out <- do.call(rbind, rows)
utils::write.table(out, "data.csv", sep = ",", row.names = FALSE, col.names = TRUE,
                   quote = FALSE, na = "")
