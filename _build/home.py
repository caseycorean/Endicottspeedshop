"""The two review entrances share these sections and all downstream destinations."""

HOME_MAIN = """<main class="page home-page ig-home" id="main">
<section class="ig-hero" aria-labelledby="home-title">
  <div class="ig-hero-inner">
    <div class="home-intro">
      <p class="ig-eyebrow">Measure. Test. Improve.</p>
      <h1 id="home-title">Your car.<br><em>Your experiment.</em></h1>
      <p class="ig-lede">Change a gear, a tire or a part. See what it does to grip, balance and acceleration before you buy.</p>
      <div class="ig-hero-actions hero-actions" data-home-vehicle data-lab-root="__REL__experience/">
        <button type="button" data-open-catalog aria-haspopup="dialog" class="hero-button">Choose your car</button>
        <a href="__REL__vehicles/">Vehicle specifications</a>
      </div>
      <noscript><p><a href="__REL__tools/">Browse calculators</a></p></noscript>
      <section class="home-intentions" aria-labelledby="intent-title">
        <h2 id="intent-title">What are you working on?</h2>
        <div class="ig-paths intent-choices">
          <a class="ig-path intent-choice" href="__REL__experience/#build"><strong>Improve my car</strong><span>Try a part, a gear or a chassis change.</span></a>
          <a class="ig-path intent-choice" href="__REL__experience/#compare"><strong>Compare vehicles</strong><span>See how two cars or two setups stack up.</span></a>
          <a class="ig-path intent-choice" href="__REL__plan/"><strong>Plan my next build</strong><span>Set a goal, record a baseline and plan your tests.</span></a>
          <a class="ig-path intent-choice" href="__REL__learn/"><strong>Understand the engineering</strong><span>Explore what makes the numbers move.</span></a>
        </div>
      </section>
    </div>
    <div class="home-example">
      <div class="ig-live" data-home-live aria-live="polite">
        <p class="ig-live-cap">Example · ESS model estimate</p>
      </div>
      <div class="home-direct">
        <a href="__REL__experience/#performance">Gearing &amp; traction</a>
        <a href="__REL__suspension-v2/">Suspension geometry</a>
      </div>
    </div>
  </div>
</section>
<section class="ig-section home-fieldnotes" aria-labelledby="field-title">
  <p class="ig-eyebrow">In the workshop</p><h2 id="field-title">From a change to a result</h2>
  <div class="ig-feature">
    <svg viewBox="0 0 220 220" role="img" aria-label="Traction circles growing from a period bias-ply tire to a modern extreme-performance tire"><g data-home-circles></g></svg>
    <div><h3>The traction circle</h3>
      <p>Every tire has one limit, shared between braking, turning and accelerating. Modern tires made it far bigger. Read why, then brake into a corner and watch which tire goes light first.</p>
      <a class="ig-btn" href="__REL__articles/traction-circle/">Read the article</a> <a class="section-link" href="__REL__grip/">Explore tire loads</a></div>
  </div>
  <div class="ig-more home-reading">
    <a href="__REL__tools/"><strong>Calculators</strong><span>Weight, balance, load transfer and spring rates</span></a>
    <a href="__REL__articles/"><strong>Engineering articles</strong><span>Grip, load transfer and weight distribution</span></a>
    <a href="__REL__build/"><strong>Engineering research</strong><span>How ESS measures and tests a change</span></a>
  </div>
</section>
</main>"""

def homepage(rel=""):
    """Vehicle-first homepage (identity proposal v3): live gear chart for the visitor's car, four visitor paths."""
    return HOME_MAIN.replace("__REL__", rel)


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
