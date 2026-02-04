# Button Component

<cite>
**Referenced Files in This Document**
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [globals.css](file://frontend/src/app/globals.css)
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
This document provides comprehensive documentation for the Button component, focusing on its variant system, sizing options, composition patterns, accessibility, and practical usage in forms, navigation, and interactive contexts. It explains how the component integrates with Radix UI Slot for semantic HTML composition, how to customize styles, and how to maintain consistent spacing and typography across the application.

## Project Structure
The Button component resides in the UI components module and is used across multiple pages and forms. It leverages Tailwind CSS for styling and Radix UI for composition semantics.

```mermaid
graph TB
subgraph "UI Components"
BTN["Button<br/>frontend/src/components/ui/button.tsx"]
end
subgraph "Usage Examples"
LOGIN["Login Form<br/>frontend/src/components/auth/login-form.tsx"]
CREATE["Create Delivery Page<br/>frontend/src/app/deliveries/create/page.tsx"]
end
subgraph "Styling & Theming"
UTILS["Utility Functions<br/>frontend/src/lib/utils.ts"]
TAILWIND["Tailwind Config<br/>frontend/tailwind.config.js"]
GLOBALS["Global Styles<br/>frontend/src/app/globals.css"]
end
BTN --> UTILS
BTN --> TAILWIND
BTN --> GLOBALS
LOGIN --> BTN
CREATE --> BTN
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L100-L112)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L1-L95)
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L100-L112)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)

## Core Components
The Button component is built with:
- Class Variance Authority (CVA) for variant and size definitions
- Radix UI Slot for semantic composition via the asChild prop
- Tailwind CSS for responsive and theme-aware styling
- Utility function cn for merging class names

Key capabilities:
- Variant system: default, destructive, outline, secondary, ghost, link
- Size variants: default, sm, lg, icon
- Composition: renders a native button or wraps children via asChild
- Accessibility: focus-visible ring, disabled state handling, semantic markup

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L39)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53)

## Architecture Overview
The Button component composes styling and behavior using CVA and Radix Slot. It integrates with the global design system through Tailwind configuration and CSS variables.

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant Btn as "Button Component"
participant CVA as "Class Variance Authority"
participant Radix as "Radix Slot"
participant DOM as "DOM Element"
Dev->>Btn : Render with props (variant, size, asChild)
Btn->>CVA : Compute variant and size classes
CVA-->>Btn : Merged base + variant + size classes
alt asChild is true
Btn->>Radix : Choose Slot wrapper
Radix-->>DOM : Render composed element
else asChild is false
Btn->>DOM : Render native button
end
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53)

## Detailed Component Analysis

### Variant System
The component supports six variants, each with distinct background, foreground, and hover behaviors aligned with the design system tokens.

- default: Primary color scheme for main actions
- destructive: Danger/error emphasis
- outline: Border and background with hover foreground/background
- secondary: Subtle alternative action
- ghost: Hover-only background/foreground for minimal prominence
- link: Inline link-like presentation

Use cases:
- default: Primary submit buttons, confirm actions
- destructive: Delete, remove, or irreversible actions
- outline: Secondary actions, selections, or neutral alternatives
- secondary: Supplementary controls
- ghost: Menu items, subtle toggles, or low-priority actions
- link: Navigational cues within text or compact actions

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L10-L20)

### Sizing Options
Four sizes are provided to match different contexts and spacing needs.

- default: Standard height and padding for general use
- sm: Compact size for dense layouts
- lg: Large touch target and prominent presence
- icon: Square aspect ratio for icon-only controls

Guidelines:
- Use default for most form and general UI controls
- Use sm for secondary or grouped controls
- Use lg for primary CTAs or when larger touch targets are needed
- Use icon for standalone icons or toolbar buttons

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L21-L26)

### Composition with asChild (Radix UI Slot)
The asChild prop enables semantic composition by rendering the Button around its children instead of a native button. This allows the Button to wrap links, spans, or other interactive elements while preserving button semantics and styling.

Behavior:
- asChild=false: Renders a native button element
- asChild=true: Wraps children using Radix Slot

Practical scenarios:
- Wrapping anchor tags inside Button for styled links
- Nesting icons or text within a Button shell
- Composing with navigation elements

Accessibility note:
- When wrapping non-interactive elements, ensure the resulting composition remains keyboard accessible and focusable.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L39)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53)

### Practical Usage Examples

#### Forms
- Login form uses Button with variant defaults and disabled state during submission.
- Typical pattern: submit Button with loading/disabled handling and destructive toast on error.

**Section sources**
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L33-L50)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L82-L84)

#### Navigation
- Ghost variant used for back navigation with icon and text.
- Pattern: ghost Button with left arrow icon and concise label.

**Section sources**
- [page.tsx](file://frontend/src/app/deliveries/create/page.tsx#L104-L111)

#### Interactive Contexts
- Combine Button with icons, labels, and destructive variant for destructive actions.
- Use size lg for prominent CTAs and size sm for compact toolbars.

[No sources needed since this section synthesizes patterns without quoting specific code]

### Accessibility Features
- Focus management: focus-visible ring for keyboard navigation
- Disabled state: pointer-events-none and reduced opacity for non-interactive states
- Semantic composition: asChild preserves accessible semantics when wrapping interactive elements

Focus and keyboard behavior:
- Tab order follows DOM order
- Enter/Space triggers activation
- Disabled buttons do not receive focus

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L7)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53)

### Customization Guidelines
- Extend variants/sizes: Add entries to the CVA definition and Tailwind classes
- Theme alignment: Use CSS variables from the design system for consistent colors
- Spacing and typography: Leverage Tailwind utilities for padding, margin, and font sizes
- Composition: Use asChild to wrap interactive elements while retaining Button styling

Integration tips:
- Keep variant and size choices consistent across the app
- Prefer semantic composition via asChild for accessibility
- Use destructive sparingly and reserve for irreversible actions

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [globals.css](file://frontend/src/app/globals.css#L13-L26)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L58)

## Dependency Analysis
The Button component relies on:
- Radix UI Slot for composition
- Class Variance Authority for variant and size logic
- Tailwind CSS and Tailwind Merge for class composition
- Global design tokens for theme consistency

```mermaid
graph LR
BTN["Button Component"]
SLOT["@radix-ui/react-slot"]
CVA["class-variance-authority"]
CN["cn (clsx + tailwind-merge)"]
TW["Tailwind CSS"]
BTN --> SLOT
BTN --> CVA
BTN --> CN
BTN --> TW
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L4)
- [package.json](file://frontend/package.json#L24-L28)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L4)
- [package.json](file://frontend/package.json#L24-L28)

## Performance Considerations
- Minimal re-renders: Button is a lightweight component; avoid unnecessary wrappers
- Class merging: Use cn to prevent excessive class concatenation
- Variant caching: CVA computes classes once per render; keep variant/state stable
- Bundle size: Import only required variants/sizes to reduce unused CSS

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- asChild not working: Ensure children are valid interactive elements and pass through event handlers
- Disabled state not visible: Verify disabled prop is applied and Tailwind utilities are loaded
- Focus ring missing: Confirm focus-visible utilities are included in the build
- Variant mismatch: Check that variant names match CVA definitions and Tailwind classes exist

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L7)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53)

## Conclusion
The Button component offers a flexible, accessible, and theme-aligned foundation for interactive UI. Its variant and size systems support diverse use cases, while asChild enables semantic composition. By aligning with the design system and following the customization guidelines, teams can maintain consistent spacing, typography, and behavior across forms, navigation, and interactive contexts.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Reference
- Props:
  - variant: One of default, destructive, outline, secondary, ghost, link
  - size: One of default, sm, lg, icon
  - asChild: Boolean to enable Radix Slot composition
  - Additional button attributes supported via ButtonProps extension

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L39)

### Design Tokens and Theming
- Primary, secondary, destructive, and accent tokens are defined in CSS variables and Tailwind theme
- Use these tokens consistently across variants and sizes

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L13-L26)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L58)