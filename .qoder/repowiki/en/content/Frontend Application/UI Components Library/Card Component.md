# Card Component

<cite>
**Referenced Files in This Document**
- [card.tsx](file://frontend/src/components/ui/card.tsx)
- [globals.css](file://frontend/src/app/globals.css)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [package.json](file://frontend/package.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive documentation for the Card component used throughout the frontend. It focuses on layout patterns, content organization, and visual hierarchy. It documents card variants for different content types (data cards, informational cards, and content containers), explains header, body, and footer composition patterns with spacing and typography, and demonstrates usage in dashboards, data displays, and content containers. It also covers responsive behavior, shadow/elevation styling, guidelines for composition and nested components, and accessibility considerations.

## Project Structure
The Card component is implemented as a reusable UI primitive and is composed of multiple sub-components that work together to form a cohesive card pattern. The styling system leverages Tailwind CSS with CSS custom properties for theme tokens.

```mermaid
graph TB
subgraph "UI Primitives"
Card["Card<br/>Container"]
CardHeader["CardHeader<br/>Header area"]
CardTitle["CardTitle<br/>Primary heading"]
CardDescription["CardDescription<br/>Subtitle/description"]
CardContent["CardContent<br/>Body content"]
CardFooter["CardFooter<br/>Footer actions"]
end
subgraph "Styling System"
Tailwind["Tailwind CSS"]
Theme["CSS Variables<br/>Theme Tokens"]
end
Card --> CardHeader
Card --> CardContent
Card --> CardFooter
CardHeader --> CardTitle
CardHeader --> CardDescription
Card -.uses.-> Tailwind
CardHeader -.uses.-> Tailwind
CardTitle -.uses.-> Tailwind
CardDescription -.uses.-> Tailwind
CardContent -.uses.-> Tailwind
CardFooter -.uses.-> Tailwind
Tailwind --> Theme
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L58)
- [globals.css](file://frontend/src/app/globals.css#L5-L45)

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L45)

## Core Components
The Card component family consists of seven parts:
- Card: Base container with rounded corners, border, background, and subtle shadow.
- CardHeader: Columnar layout for header content with vertical spacing and padding.
- CardTitle: Primary heading with large, bold typography and tight line height.
- CardDescription: Subtitle/description with muted color and smaller size.
- CardContent: Body area with top padding reset for seamless stacking.
- CardFooter: Footer area aligned for action buttons and indicators.

Key characteristics:
- Theming via CSS variables for background, foreground, and border.
- Consistent spacing using padding and space utilities.
- Typography scales optimized for content hierarchy.
- Responsive grid usage in parent components for adaptive layouts.

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

## Architecture Overview
The Card component integrates with the broader UI ecosystem. Parent pages and feature components import Card and its sub-components to assemble dashboard tiles, lists, and informational panels. Styling is centralized through Tailwind and CSS variables, ensuring consistent appearance across themes.

```mermaid
graph TB
Page["Dashboard Page<br/>(page.tsx)"]
Metrics["Dashboard Metrics<br/>(dashboard-metrics.tsx)"]
DeliveryList["Delivery List<br/>(delivery-list.tsx)"]
CardComp["Card Family<br/>(card.tsx)"]
Utils["Formatting Utilities<br/>(utils.ts)"]
Theme["Tailwind + CSS Variables<br/>(globals.css, tailwind.config.js)"]
Page --> CardComp
Page --> Utils
Metrics --> CardComp
DeliveryList --> CardComp
CardComp --> Theme
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L1-L206)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [globals.css](file://frontend/src/app/globals.css#L1-L45)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)

## Detailed Component Analysis

### Card Layout Patterns and Composition
- Header pattern: Use CardHeader with CardTitle and optional CardDescription to establish context and metadata.
- Body pattern: Use CardContent for dense content areas; avoid extra top padding to align with header.
- Footer pattern: Use CardFooter for action buttons or summary indicators; keep consistent spacing.
- Spacing: Vertical rhythm achieved via space utilities in CardHeader and padding resets in CardContent/Footer.
- Typography: CardTitle establishes hierarchy; CardDescription provides supporting text; body content uses standard text sizes.

Usage examples:
- Dashboard metrics tiles: Combine CardHeader (title + icon) and CardContent (value + trend).
- Delivery list: Use CardHeader (title + description + actions) and CardContent (responsive grid of delivery details).
- Analytics panels: Use CardHeader (title + description) and CardContent (key-value pairs or status indicators).

Responsive behavior:
- Parent components use responsive grid classes to adapt card arrangements across breakpoints.
- Inner content uses grid and flex utilities to maintain readability and alignment.

Accessibility:
- Semantic headings: CardTitle renders as a heading element to preserve document structure.
- Focusable actions: Buttons inside CardContent receive keyboard focus and visible focus styles.
- Color contrast: Theme tokens ensure sufficient contrast in both light and dark modes.

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L19-L68)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L76-L187)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)

### Card Variants and Use Cases
- Data cards: Lightweight containers displaying KPIs or metrics with icons and trend indicators.
  - Example: Active deliveries, available drivers, revenue, fairness score.
- Informational cards: Containers for lists, summaries, and system status with descriptive headers.
  - Example: Recent deliveries, available drivers, ML model status, system health.
- Content containers: Panels grouping related actions and controls.
  - Example: Delivery list with filters, actions, and modals.

Composition guidelines:
- Prefer CardHeader + CardContent for most informational displays.
- Add CardFooter when actions are required at the bottom.
- Keep header concise; delegate details to CardContent.

**Section sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L169-L347)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L76-L187)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)

### Typography and Visual Hierarchy
- CardTitle: Large, bold, and tightly leading to anchor the card’s purpose.
- CardDescription: Smaller, muted text to support the title without competing visually.
- Body text: Standard paragraph sizes within CardContent for readability.
- Icons and badges: Used alongside titles to convey meaning quickly and improve scannability.

Spacing and padding:
- CardHeader applies internal padding and vertical spacing to separate title from description.
- CardContent resets top padding to align with header content.
- CardFooter maintains consistent padding for action alignment.

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L27-L68)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L104-L158)

### Responsive Behavior and Elevation
- Grid-based responsiveness: Parent components use responsive grid classes to stack or tile cards on small screens and lay them out in multiple columns on larger screens.
- Elevation/shadow: Cards use a subtle shadow and rounded corners to imply elevation against the page background.
- Dark mode: Theme tokens switch colors for backgrounds and foregrounds, maintaining consistent elevation perception.

**Section sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L58)
- [globals.css](file://frontend/src/app/globals.css#L5-L45)

### Nested Components and Interactive Elements
- Buttons: Used within CardContent and CardFooter for actions like “View Details” or “New Delivery.”
- Badges: Used to represent status, priority, difficulty, and workload with contextual colors.
- Dialogs: Triggered from within cards to show details or create new items.
- Formatting utilities: Currency, distance, duration, and date formatting enhance readability.

**Section sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L169-L347)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L76-L206)
- [utils.ts](file://frontend/src/lib/utils.ts#L8-L50)

### Accessibility Considerations
- Headings: CardTitle renders as a heading element to preserve semantic structure.
- Focus management: Buttons and interactive elements receive focus and visible focus styles.
- Color contrast: Theme tokens ensure readable text on backgrounds across light and dark modes.
- Keyboard navigation: Tabs and buttons remain operable via keyboard within card containers.
- ARIA roles: No additional ARIA roles are required; semantic HTML and proper heading hierarchy suffice.

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L27-L40)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L169-L347)

## Architecture Overview

```mermaid
sequenceDiagram
participant User as "User"
participant Page as "Dashboard Page"
participant Card as "Card Component"
participant Content as "CardContent/CardHeader"
User->>Page : Navigate to dashboard
Page->>Card : Render metrics cards
Card->>Content : Compose header (title + icon)
Card->>Content : Compose body (value + description)
User->>Card : Click "View Details"
Card-->>Page : Trigger navigation
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)

## Detailed Component Analysis

### Card Class Relationships

```mermaid
classDiagram
class Card {
+HTMLDivElement ref
+HTMLAttributes props
}
class CardHeader {
+HTMLDivElement ref
+HTMLAttributes props
}
class CardTitle {
+HTMLHeadingElement ref
+HTMLAttributes props
}
class CardDescription {
+HTMLParagraphElement ref
+HTMLAttributes props
}
class CardContent {
+HTMLDivElement ref
+HTMLAttributes props
}
class CardFooter {
+HTMLDivElement ref
+HTMLAttributes props
}
Card --> CardHeader : "contains"
Card --> CardContent : "contains"
Card --> CardFooter : "contains"
CardHeader --> CardTitle : "contains"
CardHeader --> CardDescription : "contains"
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

### Card Usage in Dashboards

```mermaid
flowchart TD
Start(["Render Dashboard"]) --> LoadData["Load metrics and lists"]
LoadData --> Grid["Apply responsive grid"]
Grid --> MetricCards["Render metric cards"]
Grid --> InfoCards["Render info cards"]
MetricCards --> Header["CardHeader with title + icon"]
MetricCards --> Body["CardContent with value + trend"]
InfoCards --> Header2["CardHeader with title + description"]
InfoCards --> Body2["CardContent with list/grid"]
Body --> End(["Ready"])
Body2 --> End
```

**Diagram sources**
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L159)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L10-L89)

### Card Usage in Lists and Content Containers

```mermaid
flowchart TD
Start(["Render Delivery List"]) --> Loading{"Loading?"}
Loading --> |Yes| Skeleton["Render skeleton cards"]
Loading --> |No| Header["CardHeader with title + actions"]
Header --> Body["CardContent with grid of items"]
Body --> Actions["Buttons and badges"]
Actions --> End(["Interactive list"])
```

**Diagram sources**
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L55-L187)

## Dependency Analysis

```mermaid
graph LR
Card["Card Component<br/>(card.tsx)"]
Tailwind["Tailwind CSS"]
Theme["CSS Variables<br/>(globals.css)"]
Config["Tailwind Config<br/>(tailwind.config.js)"]
Utils["Formatting Utils<br/>(utils.ts)"]
Page["Dashboard Page<br/>(page.tsx)"]
Metrics["Dashboard Metrics<br/>(dashboard-metrics.tsx)"]
List["Delivery List<br/>(delivery-list.tsx)"]
Card --> Tailwind
Tailwind --> Theme
Tailwind --> Config
Page --> Card
Page --> Utils
Metrics --> Card
List --> Card
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L45)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx#L1-L352)
- [dashboard-metrics.tsx](file://frontend/src/components/dashboard/dashboard-metrics.tsx#L1-L89)
- [delivery-list.tsx](file://frontend/src/components/dashboard/delivery-list.tsx#L1-L206)

**Section sources**
- [package.json](file://frontend/package.json#L12-L44)

## Performance Considerations
- Minimal rendering cost: Card components are lightweight wrappers with minimal logic.
- CSS-driven styling: Leverages compiled Tailwind classes for efficient rendering.
- Responsive grids: Parent components manage layout performance; keep card content lean.
- Skeleton loading: Use skeleton cards during initial loads to improve perceived performance.

## Troubleshooting Guide
- Typography issues: Ensure CardTitle and CardDescription are used within CardHeader for correct hierarchy.
- Spacing inconsistencies: Verify that CardContent does not add unintended top padding by relying on built-in resets.
- Contrast problems: Confirm theme tokens are applied; switch to dark mode to validate contrast.
- Interactive focus: Test keyboard navigation within cards; ensure buttons and links are reachable.

## Conclusion
The Card component provides a flexible, theme-aware foundation for organizing content across dashboards and data displays. By combining CardHeader, CardTitle, CardDescription, CardContent, and CardFooter, developers can create consistent, accessible, and responsive layouts. The component’s design supports multiple content types—from data cards to informational panels—while maintaining strong visual hierarchy and usability.

## Appendices

### Best Practices Checklist
- Use CardHeader for titles and descriptions; place icons or badges in the header area.
- Place actionable buttons in CardFooter for consistent placement.
- Keep CardContent focused; avoid excessive nesting.
- Apply responsive grid classes at the parent level for adaptive layouts.
- Use formatting utilities for consistent presentation of numbers and dates.
- Validate accessibility by checking headings, focus order, and color contrast.