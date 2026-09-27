---
name: Desert Horizon Luxury
colors:
  surface: '#fff8f0'
  surface-dim: '#e1d9cc'
  surface-bright: '#fff8f0'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#fbf3e5'
  surface-container: '#f5eddf'
  surface-container-high: '#efe7da'
  surface-container-highest: '#eae1d4'
  on-surface: '#1f1b13'
  on-surface-variant: '#4d4635'
  inverse-surface: '#343027'
  inverse-on-surface: '#f8f0e2'
  outline: '#7f7663'
  outline-variant: '#d0c5af'
  surface-tint: '#735c00'
  primary: '#735c00'
  on-primary: '#ffffff'
  primary-container: '#d4af37'
  on-primary-container: '#554300'
  inverse-primary: '#e9c349'
  secondary: '#5f5e5e'
  on-secondary: '#ffffff'
  secondary-container: '#e5e2e1'
  on-secondary-container: '#656464'
  tertiary: '#5e604d'
  on-tertiary: '#ffffff'
  tertiary-container: '#b4b49d'
  on-tertiary-container: '#454634'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#ffe088'
  primary-fixed-dim: '#e9c349'
  on-primary-fixed: '#241a00'
  on-primary-fixed-variant: '#574500'
  secondary-fixed: '#e5e2e1'
  secondary-fixed-dim: '#c8c6c5'
  on-secondary-fixed: '#1c1b1b'
  on-secondary-fixed-variant: '#474646'
  tertiary-fixed: '#e4e4cc'
  tertiary-fixed-dim: '#c8c8b0'
  on-tertiary-fixed: '#1b1d0e'
  on-tertiary-fixed-variant: '#474836'
  background: '#fff8f0'
  on-background: '#1f1b13'
  surface-variant: '#eae1d4'
typography:
  display-lg:
    fontFamily: EB Garamond
    fontSize: 64px
    fontWeight: '500'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: EB Garamond
    fontSize: 48px
    fontWeight: '500'
    lineHeight: '1.2'
  headline-lg-mobile:
    fontFamily: EB Garamond
    fontSize: 32px
    fontWeight: '500'
    lineHeight: '1.2'
  headline-md:
    fontFamily: EB Garamond
    fontSize: 32px
    fontWeight: '500'
    lineHeight: '1.3'
  body-lg:
    fontFamily: Manrope
    fontSize: 18px
    fontWeight: '400'
    lineHeight: '1.6'
  body-md:
    fontFamily: Manrope
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.5'
  label-caps:
    fontFamily: Manrope
    fontSize: 12px
    fontWeight: '700'
    lineHeight: '1.2'
    letterSpacing: 0.1em
  quote:
    fontFamily: EB Garamond
    fontSize: 24px
    fontWeight: '400'
    lineHeight: '1.4'
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  unit: 8px
  container-max: 1280px
  gutter: 24px
  margin-desktop: 64px
  margin-mobile: 20px
  section-gap: 120px
---

## Brand & Style

This design system embodies the spirit of bespoke, high-end travel—blending the timeless elegance of heritage luxury with the raw excitement of global exploration. The aesthetic is **Editorial Minimalism** meets **Modern Corporate**, prioritizing expansive whitespace, curated imagery, and a refined color palette that feels both grounded and aspirational.

The target audience is the discerning traveler who values exclusivity and cultural depth. The UI should evoke a sense of calm confidence and prestige. By utilizing high-contrast typography and subtle textural shifts, the design system transforms digital interfaces into a virtual concierge experience.

Influences include:
- **Editorial Layouts:** Large-scale headings and generous margins typical of luxury travel magazines.
- **Modern Classicism:** A balance of traditional serif authority with clean, functional sans-serif utility.
- **Tactile Premium:** Subtle use of gold accents and layered depth to suggest physical quality.

## Colors

The palette is rooted in an **Elegant Beige** (#F5F5DC) base, providing a warmer, more sophisticated alternative to pure white. **Deep Charcoal Black** (#121212) provides the structural weight and readability, while **Rich Gold** (#D4AF37) is used sparingly for interactive elements, highlights, and status indicators to denote premium value.

To subtly reference the Egyptian heritage, a "Flag Accent" system is employed:
- **Red (#CE1126):** Reserved for high-action micro-interactions, "Live" tags, or critical alerts.
- **White (#FFFFFF):** Used for elevated cards and content containers to pop against the beige background.
- **Gold & Black:** Reflecting the eagle and central band, forming the core identity.

Color application should follow a 60-30-10 rule: 60% Beige/Neutral, 30% Charcoal, 10% Gold/Accent.

## Typography

The typography system relies on the interplay between the graceful, literary curves of **EB Garamond** and the technical, geometric precision of **Manrope**.

- **Headlines:** Use EB Garamond for all primary headings. Large display sizes should use tighter letter-spacing to enhance the editorial feel.
- **Body Text:** Manrope is the workhorse for all long-form content, ensuring high legibility across mobile and desktop.
- **Labels & Navigation:** Small-caps Manrope with increased tracking (letter-spacing) is used to denote luxury and organization.
- **Hierarchical Scale:** Headlines should be significantly larger than body text to create a dramatic, magazine-style contrast.

## Layout & Spacing

This design system utilizes a **Fixed Grid** approach for desktop to maintain a controlled, gallery-like presentation, transitioning to a fluid model for mobile.

- **Grid:** A 12-column grid on desktop with generous 64px outer margins to "frame" the content.
- **Rhythm:** An 8px base unit drives all spacing. Component padding should lean towards "airy"—favoring larger gaps (32px, 48px) to prevent the UI from feeling cluttered.
- **Sectioning:** Vertical rhythm is defined by large gaps (up to 120px) between major content sections, allowing imagery and typography room to breathe.
- **Mobile Adaptivity:** Gutters shrink to 16px and margins to 20px. Display headings scale down significantly to ensure they don't break across lines awkwardly.

## Elevation & Depth

Depth is achieved through **Tonal Layers** and **Ambient Shadows** rather than heavy skeuomorphism. 

1.  **Base Layer:** The Beige (#F5F5DC) canvas.
2.  **Elevated Cards:** Pure white (#FFFFFF) surfaces with very soft, diffused shadows (Blur: 30px, Opacity: 4%, Color: Charcoal). This creates a "floated paper" effect.
3.  **Interactive Elements:** Gold accents provide a "visual lift." Buttons may use a slight inner glow or a subtle 1px gold border to signify premium interactivity.
4.  **Imagery:** Photos are often treated as the deepest layer or the most prominent "surface," sometimes breaking the grid or overlapping borders to create a dynamic, adventurous sense of depth.

## Shapes

The shape language is primarily **Soft** (0.25rem / 4px). This minimal rounding takes the edge off the "brutalist" sharp corners while maintaining a structured, architectural feel.

- **Standard Elements:** Inputs, buttons, and small cards use the base 4px radius.
- **Large Cards:** Pricing cards and itinerary blocks use 8px (`rounded-lg`) to feel more substantial.
- **Immersive Elements:** Image placeholders can occasionally remain sharp (0px) when used in full-width hero sections to emphasize the "editorial" frame.
- **Iconography:** Use thin-stroke, linear icons with capped ends, mirroring the refinement of the serif typeface.

## Components

### Travel Itineraries
Itineraries should be presented as a vertical timeline. Use a thin Charcoal line with Gold circular nodes. Each "stop" is a card with a Manrope label for time/location and an EB Garamond headline for the activity name.

### Pricing Cards
Pricing cards use a White background to stand out from the Beige canvas. The price point is set in EB Garamond (Gold), while features are listed in Manrope (Charcoal). The primary Call-to-Action is a Gold button with White text.

### Immersive Imagery Placeholders
Placeholders should maintain 16:9 or 4:5 aspect ratios. They feature a subtle "Gold Dust" overlay or a 1px Gold internal border. Captions should be placed in the bottom-left corner, using White Manrope on a soft Charcoal gradient scrim.

### Buttons
- **Primary:** Solid Gold background, White text, 4px radius. High-tracking labels.
- **Secondary:** Transparent background, 1px Charcoal or Gold border.
- **Tertiary/Ghost:** Charcoal text with a Gold underline that expands on hover.

### Input Fields
Minimalist design: A single Charcoal bottom border. The label sits above in small-caps Manrope. Focus state changes the bottom border to Gold.