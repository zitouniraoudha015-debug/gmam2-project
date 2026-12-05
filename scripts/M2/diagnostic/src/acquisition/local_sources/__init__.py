"""
Local sources acquisition package (INS, BCT, STEG, ministry, JORT).

Purpose: one isolated parser module per local Tunisian source, so one
failure never stops the rest of the pipeline (see configs/sources.yaml
category 'local_sources'). All of these are SCRAPER access_type with
robots_txt_status TO_CHECK — no scraping occurs until the fetch layer
(src/fetch) is implemented and each source's robots.txt/terms are verified.

Status: NOT IMPLEMENTED.
"""
