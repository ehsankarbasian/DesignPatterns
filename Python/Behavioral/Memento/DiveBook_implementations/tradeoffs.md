# Memento — Trade-offs of the Three Book Implementations

## 1. Implementation based on nested classes

- The Memento class is nested inside the Originator.
- The Originator can create snapshots and restore its own state from them.
- The Caretaker only stores and returns mementos; it cannot inspect or modify their state.
- This is the cleanest option when the language supports nested classes.

**Main cost**

- Creates a tight structural coupling between Originator and Memento.
- Multiple independent Originator/Memento pairs may be harder to express.

## 2. Implementation based on an intermediate interface

- The Caretaker works with a Memento through a narrow interface.
- The Originator works with the concrete memento directly.
- Because the classes are separate, snapshot members generally have to be public or otherwise accessible.

**Main cost**

- The interface mainly restricts the Caretaker by convention.
- Any code that can access the concrete memento can also access its state.
- Encapsulation is therefore weaker by design.

## 3. Implementation with even stricter encapsulation

- Both Originator and Memento expose interfaces.
- Each memento keeps a link to the originator that created it.
- Restoration is implemented by the memento itself, e.g. `memento.restore()`.
- The Caretaker does not need to know the concrete Originator type.
- Several Originator/Memento pairs can coexist, and the Caretaker can manage them through the common Memento interface.

**Main cost**

- More classes, interfaces, and indirection.
- The originator must expose suitable setters for the memento.
- Coupling between memento and originator remains, but is hidden behind restore behaviour.

## Python-specific assessment

Python does not provide Java/C++-style enforced private access:

- `_text` is convention, not enforcement.
- `__text` enables name mangling, but the value remains reachable as `_ClassName__text`.
- Properties and setters guide normal use but do not create a security boundary.
- A frozen dataclass can prevent ordinary attribute assignment, but it is not immutable in a security sense and may still contain mutable objects.
- `__slots__` controls attribute layout; it does not make attributes private.

Therefore, in Python, “stricter encapsulation” means a clearer public contract and less accidental coupling. It should not be presented as a security guarantee. Method 3 is useful pedagogically and architecturally, but its runtime protection remains conventional.

## Practical selection guide

- Use nested classes when modelling a small, single Originator/Memento pair and the language supports them naturally.
- Use an intermediate interface when the Caretaker genuinely only needs metadata or a small common contract.
- Use the stricter design when restoration belongs with the snapshot and the Caretaker must remain independent from concrete Originators.

There is no universally best method. The choice depends on whether the priority is minimal structure, Caretaker independence, multiple originator types, or protection against accidental state access.

## Reference relation to Command

In the book pseudocode, Command objects can act as caretakers: a command requests a snapshot before changing the editor and calls `restore()` when undo is requested. This differs from a standalone Caretaker stack: the snapshot belongs to the command that is about to perform an operation.
