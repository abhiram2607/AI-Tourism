{
  "brand": {
    "name": "Kashi Compass",
    "attributes": [
      "warm + welcoming for tourists",
      "trustworthy + grounded (citations-first)",
      "enterprise-grade + data-dense for admin",
      "accessible + calm reading experience"
    ],
    "visual_personality": {
      "tourist_side": "Soft editorial warmth (paper-like neutrals) + river-teal accents + saffron highlights. Feels like a premium travel guide.",
      "admin_side": "Clean analytical surfaces with restrained color; status colors + teal accent; optional dark mode only for admin views (no gradients)."
    },
    "inspiration_refs": {
      "travel_ai": [
        {
          "title": "Orbix Studio – AI Travel Trip Planner case study",
          "url": "https://orbix.studio/case-study/ai-travel-trip-planner-ux-ui"
        },
        {
          "title": "Behance – Tripify AI Trip Planner UI Kit",
          "url": "https://www.behance.net/gallery/184565929/Tripify-AI-Trip-Planner-App-UI-Kit"
        },
        {
          "title": "Behance – Travelia Travel App UI Kit",
          "url": "https://www.behance.net/gallery/228491759/Travelia-Travel-App-UI-Kit"
        }
      ],
      "admin_observability": [
        {
          "title": "Langfuse – Custom dashboards docs",
          "url": "https://langfuse.com/docs/metrics/features/custom-dashboards"
        },
        {
          "title": "Langfuse changelog – Any table is a chart (2026)",
          "url": "https://langfuse.com/changelog/2026-07-24-any-table-is-a-chart"
        },
        {
          "title": "DeepWiki – Langfuse dashboard & analytics",
          "url": "https://deepwiki.com/langfuse/langfuse/9.7-dashboard-and-analytics"
        }
      ]
    }
  },

  "design_tokens": {
    "notes": [
      "Replace the default grayscale shadcn tokens in /frontend/src/index.css with this palette (HSL values).",
      "No transparent backgrounds. Cards are solid.",
      "Gradients are decorative only and must not exceed 20% viewport."
    ],

    "css_custom_properties": {
      "font": {
        "--font-sans": "\"Figtree\", ui-sans-serif, system-ui",
        "--font-display": "\"Brockmann\", \"Space Grotesk\", \"Figtree\", ui-sans-serif",
        "--font-mono": "\"IBM Plex Mono\", ui-monospace"
      },

      "radius": {
        "--radius": "0.75rem",
        "--radius-lg": "1rem",
        "--radius-xl": "1.25rem"
      },

      "shadow": {
        "--shadow-sm": "0 1px 2px rgba(16, 24, 40, 0.06)",
        "--shadow-md": "0 8px 24px rgba(16, 24, 40, 0.10)",
        "--shadow-lg": "0 18px 50px rgba(16, 24, 40, 0.14)",
        "--shadow-inset": "inset 0 1px 0 rgba(255,255,255,0.7)"
      },

      "color_system_hsl": {
        "--background": "36 33% 98%",
        "--foreground": "222 22% 12%",

        "--card": "0 0% 100%",
        "--card-foreground": "222 22% 12%",

        "--popover": "0 0% 100%",
        "--popover-foreground": "222 22% 12%",

        "--primary": "186 72% 28%",
        "--primary-foreground": "0 0% 100%",

        "--secondary": "36 28% 94%",
        "--secondary-foreground": "222 22% 12%",

        "--muted": "36 22% 92%",
        "--muted-foreground": "222 10% 42%",

        "--accent": "28 92% 56%",
        "--accent-foreground": "222 22% 12%",

        "--border": "36 18% 86%",
        "--input": "36 18% 86%",
        "--ring": "186 72% 28%",

        "--destructive": "0 72% 52%",
        "--destructive-foreground": "0 0% 100%",

        "--success": "152 52% 34%",
        "--warning": "38 92% 50%",
        "--info": "206 78% 44%",

        "--chart-1": "186 72% 28%",
        "--chart-2": "28 92% 56%",
        "--chart-3": "206 78% 44%",
        "--chart-4": "152 52% 34%",
        "--chart-5": "222 10% 42%"
      },

      "admin_dark_mode_hsl_optional": {
        "--background": "222 22% 10%",
        "--foreground": "36 33% 96%",
        "--card": "222 22% 12%",
        "--card-foreground": "36 33% 96%",
        "--border": "222 14% 22%",
        "--muted": "222 14% 18%",
        "--muted-foreground": "36 10% 70%",
        "--primary": "186 70% 45%",
        "--primary-foreground": "222 22% 10%",
        "--ring": "186 70% 45%"
      },

      "gradients_restricted": {
        "hero_background": "linear-gradient(135deg, hsl(36 33% 98%) 0%, hsl(36 28% 94%) 45%, hsl(186 40% 92%) 100%)",
        "decorative_accent": "radial-gradient(closest-side, hsla(28, 92%, 56%, 0.18), transparent 70%)"
      },

      "texture": {
        "noise_overlay_css": "background-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)' opacity='.08'/%3E%3C/svg%3E\");"
      }
    }
  },

  "typography": {
    "google_fonts_to_add": [
      {
        "family": "Figtree",
        "weights": ["400", "500", "600", "700"]
      },
      {
        "family": "Space Grotesk",
        "weights": ["500", "600", "700"]
      },
      {
        "family": "IBM Plex Mono",
        "weights": ["400", "500"]
      }
    ],
    "usage": {
      "display": "Space Grotesk (or Brockmann if available) for hero headings + dashboard section titles",
      "body": "Figtree for all reading text (chat answers, itinerary blocks)",
      "mono": "IBM Plex Mono for trace_id, latency, token counts"
    },
    "scale_tailwind": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight",
      "h2": "text-base md:text-lg font-medium text-muted-foreground",
      "h3": "text-xl md:text-2xl font-semibold",
      "body": "text-sm md:text-base leading-7",
      "small": "text-xs md:text-sm text-muted-foreground"
    },
    "markdown_readability": {
      "container": "prose prose-slate max-w-none prose-p:leading-7 prose-a:text-primary prose-a:underline-offset-4 prose-strong:text-foreground",
      "code": "prose-code:font-mono prose-code:text-[0.9em] prose-code:bg-muted prose-code:px-1 prose-code:py-0.5 prose-code:rounded"
    }
  },

  "layout": {
    "grid": {
      "app_max_width": "max-w-6xl",
      "content_padding": "px-4 sm:px-6 lg:px-8",
      "section_spacing": "py-10 sm:py-14 lg:py-18",
      "dashboard_grid": "grid grid-cols-12 gap-4 lg:gap-6",
      "bento_cards": "rounded-xl border bg-card shadow-[var(--shadow-sm)]"
    },
    "navigation": {
      "tourist_nav": {
        "pattern": "Top navbar + secondary subnav tabs on inner pages",
        "sticky": "sticky top-0 z-40 backdrop-blur (but keep background solid: bg-background/95 is NOT allowed; use bg-background with subtle shadow)",
        "cta": "Primary button: 'Plan my trip'"
      },
      "admin_nav": {
        "pattern": "Left sidebar (collapsible) + top utility bar (env badge, user menu)",
        "sidebar_width": "w-72 (collapsed w-16)",
        "active_state": "left border accent + bg-muted"
      }
    }
  },

  "components": {
    "component_path": {
      "shadcn_primary": "/app/frontend/src/components/ui",
      "use_these": [
        "button.jsx",
        "card.jsx",
        "badge.jsx",
        "tabs.jsx",
        "table.jsx",
        "dialog.jsx",
        "sheet.jsx",
        "drawer.jsx",
        "select.jsx",
        "checkbox.jsx",
        "switch.jsx",
        "textarea.jsx",
        "input.jsx",
        "scroll-area.jsx",
        "separator.jsx",
        "tooltip.jsx",
        "popover.jsx",
        "calendar.jsx",
        "sonner.jsx"
      ]
    },

    "tourist_chat": {
      "layout": "Two-pane on desktop: left chat thread, right context panel (Map / Sources / Debug). On mobile: Tabs (Chat | Map | Sources).",
      "message_bubbles": {
        "user": "bg-primary text-primary-foreground rounded-2xl rounded-br-md px-4 py-3 shadow-sm",
        "assistant": "bg-card border rounded-2xl rounded-bl-md px-4 py-3 shadow-sm",
        "meta": "timestamp + model badge in text-xs muted"
      },
      "citations": {
        "pattern": "Inline citation chips under answer: [Source 1] [Source 2] as Badge + Tooltip preview; click opens Drawer with excerpt + link.",
        "components": ["badge.jsx", "tooltip.jsx", "drawer.jsx", "scroll-area.jsx"],
        "chip_classes": "inline-flex items-center gap-2 rounded-full border bg-secondary px-3 py-1 text-xs hover:bg-muted transition-colors"
      },
      "map_images": {
        "pattern": "Assistant can render map image cards inline (AspectRatio + Card).",
        "components": ["aspect-ratio.jsx", "card.jsx"],
        "image_classes": "w-full rounded-lg border object-cover"
      },
      "feedback": {
        "pattern": "Thumbs up/down + optional text feedback in Dialog; show toast on submit.",
        "components": ["button.jsx", "dialog.jsx", "textarea.jsx", "sonner.jsx"],
        "microcopy": "‘Was this answer grounded and helpful?’"
      },
      "retrieval_debug": {
        "pattern": "Admin-like toggle visible to power users: Switch ‘Show retrieval details’ reveals Collapsible with candidate counts + rerank stats.",
        "components": ["switch.jsx", "collapsible.jsx", "table.jsx"],
        "classes": "bg-muted rounded-xl border p-3"
      },
      "starter_questions": {
        "pattern": "Horizontal ScrollArea of suggestion pills; click inserts into composer.",
        "components": ["scroll-area.jsx", "button.jsx"],
        "pill": "Button variant=secondary className='rounded-full'"
      },
      "composer": {
        "pattern": "Sticky bottom composer with Textarea autosize + Send button + attachment slot for map request.",
        "components": ["textarea.jsx", "button.jsx"],
        "a11y": "Enter to send, Shift+Enter newline; visible focus ring"
      }
    },

    "recommendations": {
      "preference_form": {
        "pattern": "Carded form with progressive disclosure: Destination (default Varanasi), Interests multi-select (Command), Budget slider, Traveller type Select, Accessibility Switches.",
        "components": ["card.jsx", "command.jsx", "select.jsx", "slider.jsx", "switch.jsx", "checkbox.jsx"],
        "layout": "On desktop: form left (4 cols), results right (8 cols). On mobile: stacked."
      },
      "recommendation_cards": {
        "pattern": "Ranked cards with: title, distance/time, tags, ‘Why recommended’ (2–3 bullets), sources chips, CTA ‘Add to itinerary’.",
        "components": ["card.jsx", "badge.jsx", "button.jsx", "separator.jsx"],
        "hover": "hover:shadow-[var(--shadow-md)] hover:-translate-y-0.5 transition-[box-shadow,transform] duration-200"
      }
    },

    "itinerary": {
      "timeline": {
        "pattern": "Day accordion with Morning/Afternoon/Evening blocks as mini-cards; left rail with day number + subtle saffron dot.",
        "components": ["accordion.jsx", "card.jsx", "badge.jsx", "separator.jsx"],
        "block": "rounded-xl border bg-card p-4",
        "download_copy": "Button group: Copy, Download PDF (future), Save"
      },
      "empty_state": {
        "pattern": "Illustration-free (no external assets required): use Skeleton + friendly copy + starter templates.",
        "components": ["skeleton.jsx", "button.jsx"]
      }
    },

    "landing": {
      "hero": {
        "pattern": "Left: headline + subhead + CTA. Right: stacked preview cards (Chat answer + Itinerary day + Recommendation card) in a bento column.",
        "background": "Use hero_background gradient + noise overlay (max 20% viewport height).",
        "components": ["card.jsx", "button.jsx", "badge.jsx"],
        "cta": "Primary: ‘Start planning’ Secondary: ‘See how it works’"
      },
      "features": {
        "pattern": "3x2 grid of feature cards with icon (lucide-react), title, 1–2 lines.",
        "components": ["card.jsx", "badge.jsx"]
      },
      "how_it_works": {
        "pattern": "Step timeline (1–3) with alternating alignment on desktop; stacked on mobile.",
        "components": ["separator.jsx", "badge.jsx"]
      }
    },

    "admin_dashboard": {
      "kpi_cards": {
        "pattern": "Top row: 4 KPI cards with sparkline microchart + delta badge.",
        "components": ["card.jsx", "badge.jsx"],
        "kpis": ["Total queries", "Success rate", "Avg latency", "Feedback score"]
      },
      "charts": {
        "library": "recharts",
        "patterns": [
          "Query trends (area/line)",
          "Latency percentiles (line)",
          "Success vs failure (stacked bar)",
          "Docs by category (horizontal bar)"
        ],
        "chart_container": "Card with header actions: range Select + Table|Chart Tabs"
      },
      "recent_queries_table": {
        "pattern": "Dense table with sticky header, filters, status badges, trace_id as mono link to Langfuse.",
        "components": ["table.jsx", "badge.jsx", "input.jsx", "select.jsx", "scroll-area.jsx"],
        "row_hover": "hover:bg-muted/60 (avoid transparency by using solid muted tone)"
      },
      "component_health": {
        "pattern": "Health panel with 4 services (ChromaDB, Embeddings, LLM, Langfuse) each as row with status dot + last checked + latency.",
        "components": ["card.jsx", "badge.jsx", "progress.jsx", "tooltip.jsx"],
        "status_colors": {
          "healthy": "text-[hsl(var(--success))]",
          "degraded": "text-[hsl(var(--warning))]",
          "down": "text-[hsl(var(--destructive))]"
        }
      },
      "ingestion_controls": {
        "pattern": "Danger-aware action card: ‘Run ingestion’ button with AlertDialog confirmation + progress.",
        "components": ["alert-dialog.jsx", "button.jsx", "progress.jsx", "sonner.jsx"]
      },
      "langfuse_deeplinks": {
        "pattern": "Bento cards linking to Traces / Evaluations / Prompts / Playground. Each card shows last sync time.",
        "components": ["card.jsx", "button.jsx", "badge.jsx"]
      }
    }
  },

  "motion": {
    "library": "framer-motion (recommended)",
    "principles": [
      "Use motion for entrance (fade+slide 8–12px), hover lift on cards, and chat message appear.",
      "Respect prefers-reduced-motion.",
      "Never use transition: all; only transition-[color,background-color,border-color,box-shadow,opacity]"
    ],
    "durations": {
      "fast": "150ms",
      "base": "200ms",
      "slow": "320ms"
    },
    "easings": {
      "standard": "cubic-bezier(0.2, 0.8, 0.2, 1)",
      "emphasized": "cubic-bezier(0.2, 0.9, 0.2, 1)"
    },
    "micro_interactions": {
      "buttons": "hover: brightness(0.98) + shadow-sm; active: scale(0.98)",
      "cards": "hover:-translate-y-0.5 + shadow-md",
      "citation_chips": "hover:bg-muted; tooltip fade",
      "sidebar": "collapse/expand with width animation (admin only)"
    }
  },

  "accessibility": {
    "requirements": [
      "WCAG AA contrast for text on background/card.",
      "Visible focus ring using --ring; do not remove outline.",
      "Keyboard navigation: chat composer, citation chips, tabs, tables.",
      "Use aria-labels for icon-only buttons (thumbs, copy, download).",
      "Respect prefers-reduced-motion for framer-motion animations."
    ],
    "content_readability": [
      "Chat answers are markdown-ish: render with prose classes and generous line-height.",
      "Avoid long line lengths: keep answer container max-w-3xl inside chat pane."
    ]
  },

  "testing": {
    "data_testid_rules": {
      "must_apply_to": [
        "all buttons",
        "all links",
        "all inputs/selects/checkboxes/switches",
        "tabs triggers",
        "tables with critical info",
        "error banners",
        "KPI values",
        "trace links"
      ],
      "naming": "kebab-case describing role (not appearance)",
      "examples": [
        "data-testid=\"landing-hero-primary-cta\"",
        "data-testid=\"auth-login-submit-button\"",
        "data-testid=\"chat-composer-textarea\"",
        "data-testid=\"chat-send-button\"",
        "data-testid=\"chat-citation-chip-1\"",
        "data-testid=\"recommendations-submit-button\"",
        "data-testid=\"itinerary-generate-button\"",
        "data-testid=\"admin-kpi-total-queries\"",
        "data-testid=\"admin-recent-queries-trace-link\""
      ]
    }
  },

  "libraries": {
    "recommended": [
      {
        "name": "framer-motion",
        "why": "micro-interactions + page transitions + chat message entrance",
        "install": "npm i framer-motion",
        "usage_note_js": "Use motion.div and AnimatePresence in .js files; keep variants in plain objects."
      },
      {
        "name": "recharts",
        "why": "admin KPI trends + latency charts",
        "install": "npm i recharts",
        "usage_note_js": "Wrap charts in responsive container; use CSS vars for colors: stroke=\"hsl(var(--chart-1))\"."
      },
      {
        "name": "@tailwindcss/typography",
        "why": "readable markdown answers",
        "install": "npm i -D @tailwindcss/typography",
        "usage_note_js": "Enable plugin in tailwind.config.js; apply prose classes to answer renderer."
      }
    ]
  },

  "image_urls": {
    "hero": [
      {
        "category": "landing-hero",
        "description": "Warm architectural/heritage image for hero side panel or subtle header card background (use as <img> inside Card, not as full-bleed background).",
        "url": "https://images.unsplash.com/photo-1655747313118-431d52eb4f92?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA4Mzl8MHwxfHNlYXJjaHwyfHxJbmRpYSUyMHRlbXBsZSUyMGFyY2hpdGVjdHVyZSUyMHdhcm0lMjBsaWdodHxlbnwwfHx8b3JhbmdlfDE3ODUxODE4ODR8MA&ixlib=rb-4.1.0&q=85"
      },
      {
        "category": "landing-hero",
        "description": "Warm doorway/texture shot for small decorative card or section divider (keep gradients minimal; this adds warmth without gradients).",
        "url": "https://images.unsplash.com/photo-1647962939133-7436f05ddf7d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA4Mzl8MHwxfHNlYXJjaHwxfHxJbmRpYSUyMHRlbXBsZSUyMGFyY2hpdGVjdHVyZSUyMHdhcm0lMjBsaWdodHxlbnwwfHx8b3JhbmdlfDE3ODUxODE4ODR8MA&ixlib=rb-4.1.0&q=85"
      }
    ],
    "fallback": [
      {
        "category": "generic",
        "description": "If Varanasi-specific ghats images fail to fetch, use iconography + map snapshots generated server-side; keep UI image-light.",
        "url": ""
      }
    ]
  },

  "instructions_to_main_agent": {
    "global_css_cleanup": [
      "Remove CRA demo styles in /frontend/src/App.css (App-header centering etc).",
      "Update /frontend/src/index.css :root tokens to the provided HSL palette; keep shadcn structure.",
      "Add font imports in index.html (Google Fonts) and set body font-family to var(--font-sans).",
      "Add @tailwindcss/typography plugin and use prose classes for AI answers."
    ],
    "page_skeletons": {
      "landing": [
        "Hero (max 20% viewport gradient) + bento preview cards",
        "Features grid",
        "How it works timeline",
        "CTA band (solid background, no gradient)"
      ],
      "auth": [
        "Split layout on desktop: left brand panel (solid muted), right form card",
        "Role-based redirect after login"
      ],
      "tourist_chat": [
        "Desktop split: Chat + Context panel",
        "Mobile tabs: Chat/Map/Sources",
        "Citations as chips -> Drawer",
        "Feedback dialog + sonner toast",
        "Retrieval debug toggle -> Collapsible"
      ],
      "recommendations": [
        "Form left, results right",
        "Cards with ‘why recommended’ + sources chips",
        "Add-to-itinerary CTA"
      ],
      "itinerary": [
        "Form header card",
        "Accordion days with time blocks",
        "Copy/download actions"
      ],
      "admin": [
        "Sidebar + top bar",
        "KPI cards row",
        "Charts section (Recharts)",
        "Recent queries table with trace links",
        "Health + ingestion controls + Langfuse deep links"
      ]
    },
    "component_state_rules": [
      "Buttons: primary uses --primary; secondary uses --secondary; ghost for icon-only.",
      "Badges: use for status + tags; keep rounded-full.",
      "Tables: sticky header + zebra via bg-muted on alternate rows (solid).",
      "Do not use transparent overlays; use solid muted backgrounds."
    ],
    "data_testid": "Add data-testid to every interactive element and key KPI/value per testing section."
  }
}

<General UI UX Design Guidelines>  
    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms
    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text
   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json

 **GRADIENT RESTRICTION RULE**
NEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc
NEVER use dark gradients for logo, testimonial, footer etc
NEVER let gradients cover more than 20% of the viewport.
NEVER apply gradients to text-heavy content or reading areas.
NEVER use gradients on small UI elements (<100px width).
NEVER stack multiple gradient layers in the same viewport.

**ENFORCEMENT RULE:**
    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors

**How and where to use:**
   • Section backgrounds (not content backgrounds)
   • Hero section header content. Eg: dark to light to dark color
   • Decorative overlays and accent elements only
   • Hero section with 2-3 mild color
   • Gradients creation can be done for any angle say horizontal, vertical or diagonal

- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**

</Font Guidelines>

- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. 
   
- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.

- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.
   
- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly
    Eg: - if it implies playful/energetic, choose a colorful scheme
           - if it implies monochrome/minimal, choose a black–white/neutral scheme

**Component Reuse:**
	- Prioritize using pre-existing components from src/components/ui when applicable
	- Create new components that match the style and conventions of existing components when needed
	- Examine existing components to understand the project's component patterns before creating new ones

**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component

**Best Practices:**
	- Use Shadcn/UI as the primary component library for consistency and accessibility
	- Import path: ./components/[component-name]

**Export Conventions:**
	- Components MUST use named exports (export const ComponentName = ...)
	- Pages MUST use default exports (export default function PageName() {...})

**Toasts:**
  - Use `sonner` for toasts"
  - Sonner component are located in `/app/src/components/ui/sonner.tsx`

Use 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.
</General UI UX Design Guidelines>
