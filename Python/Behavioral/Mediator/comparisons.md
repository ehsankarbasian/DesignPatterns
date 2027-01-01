# Mediator: Relationships with Related Patterns

> Reference notes for *Dive into Design Patterns* — Mediator chapter, "Relations to other patterns" (pp. 317–319).
> Goal: distinguish Mediator from patterns that also connect a sender to a receiver.

## 1. The Core Question

Four patterns connect a sender to a receiver. They differ in **who knows whom**, **who decides the next step**, and **whether the connection is static or dynamic**.

| Pattern | Who is connected to whom? | Who decides what happens next? | Connection type |
|---|---|---|---|
| Chain of Responsibility | Sender → chain of potential handlers | Each handler, in turn | Chain, traversed until handled |
| Command | Sender → Command object → Receiver | Command encapsulates the request | One-way, direct via the command |
| Mediator | Components → Mediator → Components | The Mediator | Indirect; components never talk directly |
| Observer | Publisher → Subscribers | Publisher notifies; subscribers react | Dynamic, one-way, publish/subscribe |

**Quick test for Mediator:** if components call each other directly, it is not Mediator. If components only know the Mediator, it is Mediator.

---

## 2. Mediator vs. Chain of Responsibility

- **Chain:** the sender does not know which handler will receive the request. The request travels along the chain until one handler deals with it or the chain ends.
- **Mediator:** the intended recipient is determined by the Mediator's coordination logic, not by walking a chain.
- Chain is about *passing a request along potential handlers*.
- Mediator is about *coordinating direct interaction between components that should not know each other*.

Example intuition: a UI event that any of several handlers may process → Chain. A dialog where a text box, a list box, and a button must enable/disable each other in a coordinated way → Mediator.

---

## 3. Mediator vs. Command

- **Command:** strictly one-way. The sender creates a Command object and hands it to the receiver; the sender does not know the receiver.
- **Mediator:** removes the direct connection entirely. Components notify the Mediator, and the Mediator decides which components react and how.
- Command *encapsulates a request as an object*.
- Mediator *centralizes interaction logic*.

In short: Command replaces a direct call with an object; Mediator replaces direct calls with a coordinator.

---

## 4. Mediator vs. Observer — the Subtle One

The book itself calls this difference "elusive." Both can look identical in code.

### Mediator
- Goal: **eliminate mutual dependencies** between components.
- All components depend on a **single, central** Mediator.
- The Mediator contains explicit coordination logic: it decides who reacts to whom.

### Observer
- Goal: **dynamic, one-way connections** between objects.
- Some objects are *upstream* (Publishers/Subjects); others are *downstream* (Subscribers/Observers).
- When a Publisher changes state, all Subscribers are notified and decide how to react.

### Where they overlap
- You can implement a Mediator **using Observer**: the Mediator acts as Publisher, components subscribe to it. It now *looks* like Observer, but it is still Mediator, because coordination is centralized.
- If instead all components are permanently linked to one Mediator, it does not resemble Observer at all — still Mediator.
- If you imagine **every** component as a Publisher, dynamically connected to every other, there is no central Mediator anymore — just a distributed network of Observers.

**One-line rule:** *central coordinator deciding interactions → Mediator; everyone broadcasting changes to listeners → Observer.*

---

## 5. Mediator vs. Facade — Easily Confused

Both organize cooperation among loosely coupled classes, which is why they are often mixed up.

### Facade
- Provides a **simplified interface** over a subsystem.
- Adds **no new functionality**; the subsystem's classes remain unaware of the Facade and can still communicate directly with each other.
- Think: *the Facade simplifies the door.*

### Mediator
- **Centralizes communication**; components only know the Mediator and never talk directly.
- Adds **new coordination behavior**: the Mediator decides how components react to each other.
- Think: *the Mediator stands in the middle and manages the traffic.*

---

## 6. Mediator: Key Trade-offs (from the chapter)

### Advantages
- **Single Responsibility:** interaction logic lives in one place (the Mediator) instead of being scattered across components.
- **Easier reuse of components:** a component depends only on the Mediator interface, not on concrete partners, so it can be reused in other contexts.

### Disadvantage
- **God Object risk:** over time, more and more coordination logic accumulates in the Mediator until it becomes a huge class that knows everything about all components.

### Design notes
- Components usually do **not** need to know who triggered them; the Mediator may pass the `sender` when notifying, but anonymity is a design choice, not a requirement.
- The Mediator interface helps replaceability and testing, but adding a new component type usually still requires changing `ConcreteMediator` — Mediator does not fully satisfy the Open/Closed Principle.
- Judge a Mediator by the cost of changing its coordination logic and by watching for God-Class growth.

---

## 7. Summary Table

| Aspect | Mediator | Facade |
|---|---|---|
| Purpose | Centralize interaction | Simplify subsystem access |
| New behavior added? | Yes — coordination logic | No |
| Do members know each other? | No — only the Mediator | Yes, they may still talk directly |
| Do members know the coordinator? | Yes | Subsystem classes: no |

| Aspect | Mediator | Observer |
|---|---|---|
| Structure | Central hub | Broadcast to subscribers |
| Direction | Many-to-many, via hub | One-to-many, Publisher → Subscribers |
| Can be built with the other? | Yes — Mediator implemented via Observer | — |