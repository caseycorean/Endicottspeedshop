"""The two review entrances share these sections and all downstream destinations."""

from spotlight import EXPERIMENTS, SPOTLIGHT, entrances, rotation


def homepage(rel=""):
    return f"""<main class="page home-page ig-home" id="main">
<section class="ig-hero home-front" aria-labelledby="home-title">
  <div class="home-front-inner">
    <div class="home-intro">
      <p class="ig-eyebrow">Measure. Test. Improve.</p>
      <h1 id="home-title">Your car. <em>Your experiment.</em></h1>
      {entrances(rel)}
      <form class="home-index-search" role="search" action="{rel}vehicles/">
        <label for="home-vehicle-search">Find vehicle specifications</label>
        <div><input id="home-vehicle-search" type="search" name="q" placeholder="Year, make or model"><button type="submit">Search</button></div>
      </form>
    </div>
    {rotation("home-spotlight", SPOTLIGHT, rel, "Spotlight")}
  </div>
</section>
<div class="home-more">
  {rotation("home-experiments", EXPERIMENTS, rel, "Experiments worth trying")}
  <section class="home-links" aria-label="Engineering resources">
    <a href="{rel}tools/">Calculators</a><a href="{rel}articles/">Engineering articles</a>
    <a href="{rel}build/">How ESS measures</a>
  </section>
</div>
</main>"""

def grip_entrance():
    return """<main class="page home-page" id="main">
<section class="alternate-entry">
  <p class="kicker">Engineering experiment</p>
  <h1>Watch the load move.</h1>
  <p class="lede">Brake and turn at the same time to see how the weight moves across all four tires.</p>
  <div class="glab" data-glab data-tools="../tools/load-transfer/" data-article="../articles/traction-circle/"></div>
  <div class="action-row"><a class="btn primary" href="../experience/#tools">Try it on your car</a>
  <a class="btn secondary" href="../">Vehicle-first entrance</a></div>
</section>
</main>"""
