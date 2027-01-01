# Code chunks extracted verbatim from Carlos Aude's Calculations.html.
# This is an evidence record, NOT a standalone runnable pipeline.
# Original linked R scripts, data, and routing graph are not present in the teammate export.
# See analysis/README.md before attempting to run.
# Report chunk 1
library(data.table)
library(igraph)
setDTthreads(3)
assets <- normalizePath("../../assets")
study <- "../../../../framing/case_selection_2026-12-09/codex-citywide-2026-12-11"
knitr::opts_knit$set(root.dir=normalizePath(study))
show_table <- function(data, labels) {
  knitr::kable(data, format="html", col.names=labels,
               align=c("l",rep("r",ncol(data)-1)), format.args=list(big.mark=","),
               table.attr='class="table"')
}

# Report chunk 2
parts <- function(file, lines) {
  eval(parse(text=readLines(file)[lines]), envir=parent.frame())
}
parts("analysis/linkage.R", 1:19)
parts("analysis/routing.R", c(1:20, 27:48, 55:56))
parts("analysis/models.R", 5:9)
parts("analysis/scenarios.R", 1:9)
parts("all_calls/prepare.R", 3:17)
parts("operations/evidence.R", 27:32)
incidents <- calls[year == 2025 & core]
incidents[, band := band_op(ALARM/1000)]
sites <- fread("general/sites.csv", colClasses=list(character="node"))
mc <- sites[rank_recent == 1]
stopifnot(nrow(incidents) == 15177, mc$id == "n41638553")

# Report chunk 3
origin <- c(base_nodes[current], base_nodes["S8_dorsey_3rd"], parcel=p3node,
            setNames(aid$node, aid$name), added=mc$node)
nodes_used <- unique(incidents$node)
travel <- distances(g, v=origin, to=nodes_used, mode="out", weights=E(g)$time_s)
rownames(travel) <- names(origin)
network <- c(plan, aid$name)
incidents[, j := match(node, nodes_used)]
traffic <- fread("operations/tables/period_fit.csv")
incidents[traffic, on="band", slope:=i.scale]

# For each destination, order the responders and keep the first one available.
ranked <- t(apply(travel[network, ], 2, order))
times <- t(travel[network, ])
ready <- avail[network]
p_none <- prod(1-ready)
p_wait <- rep(1, nrow(ranked))
pieces <- vector("list", length(network))
for (k in seq_along(network)) {
  responder <- ranked[, k]
  p_first <- p_wait * ready[responder] / (1-p_none)
  p_wait <- p_wait * (1-ready[responder])
  old <- times[cbind(seq_along(nodes_used), responder)]
  pieces[[k]] <- incidents[, .(
    band, kind, first_choice=k == 1, weight=single*p_first[j],
    before=old[j]*slope, after=travel["added", j]*slope
  )]
}
trips <- rbindlist(pieces)
trips[, saved:=pmax(0, before-after)]
sooner <- trips[saved >= 60]
stopifnot(abs(sum(sooner$weight)-mc$one) < 1e-6,
          abs(sum(trips$weight*trips$saved)/60-mc$minutes) < 1e-6,
          abs(sum(sooner[saved >= 120, weight])-mc$two) < 1e-6)
benefit <- sooner[, .(calls=sum(weight), per_day=sum(weight)/304,
                      seconds_per_call=weighted.mean(saved, weight),
                      minutes_saved=sum(saved*weight)/60)]
kinds <- sooner[, .(calls=sum(weight)), by=kind][order(-calls)]
categories <- data.table(
  wait=c("At least one minute", "One to just under two minutes", "Two minutes or more"),
  calls=round(c(mc$one, mc$one-mc$two, mc$two)),
  daily=round(c(mc$one, mc$one-mc$two, mc$two)/304, 2)
)
show_table(categories, c("Time gained", "Emergencies", "Average per day"))

# Report chunk 4
engines <- d[year %in% c(2022, 2023) & startsWith(unit,"E") & is.finite(net)]
engines[, band:=relevel(factor(band_op(roll/1000-7*3600)), "Weekday other")]
fit <- lm(travel_s ~ net*band + unit + first, engines)
engines[traffic, on="band", slope:=i.scale]
fixed <- engines[, .(seconds=mean(travel_s-slope*net)), by=band]
sooner[fixed, on="band", common:=i.seconds]
drive <- sooner[, .(before_s=weighted.mean(before+common,weight),
                    after_s=weighted.mean(after+common,weight))]
drive[, percent_shorter:=100*(1-after_s/before_s)]
show_table(round(drive, 2), c("Without Station 9, seconds", "With Station 9, seconds", "Drive reduction (%)"))

# Report chunk 5
standard <- unique(engines[, .(unit, first)])
sensitivity <- rbindlist(lapply(seq_len(nrow(standard)), function(k) {
  scenarios <- data.frame(unit=standard$unit[k], first=standard$first[k], net=0,
                          band=levels(engines$band))
  intercept <- predict(fit, scenarios)[match(sooner$band, scenarios$band)]
  sooner[, .(reduction=100*sum(saved*weight)/sum((before+intercept)*weight))]
}))
span <- round(range(sensitivity$reduction), 1)

# Report chunk 6
goal <- fread("community/als.csv")[base=="Tempe" & id %in% c(mc$id,"n330675445","NW")]
goal[, area:=c("Southern and McClintock", "Apache and Price", "Priest and University")[
  match(id, c(mc$id,"n330675445","NW"))]]
goal[, late:=n*(1-base_pct/100)]
results <- goal[order(-calls), .(area, late_before=round(late), late_after=round(late-calls),
                                gain=round(calls), reduction_pct=sprintf("%.1f%%", 100*calls/late))]
show_table(results, c("Location", "Late before", "Late after", "Fewer late", "Reduction"))

# Report chunk 7
source(file.path(assets, "impact.R"))
impact_figure(assets, drive, benefit$calls,
              results[area=="Southern and McClintock"], unique(goal$n))
