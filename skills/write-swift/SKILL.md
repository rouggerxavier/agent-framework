---
name: write-swift
description: Use para escrever Swift moderno: tipos de valor, concorrencia Swift 6, actors e protocolos.
---

# Write Swift

## Initial Response

When first invoked without a specific question, respond only with:

> I'm ready to help you write modern Swift, the way the language wants to be written.

Do not provide other information until the user asks a question.

Write Swift the way the language wants to be written, current through Swift 6.4.

**Toolchain baseline: Swift 6.3** (current release as of August 2026). Everything compiles on 6.3 unless marked ⚠, which flags unreleased Swift 6.4 features. Concurrency guidance assumes the Swift 6.2 model. If the project is on 6.1 or earlier, the `async` and `@concurrent` rules in §3 do not apply.

Through-line: **Swift is progressive-disclosure. Start with the simplest, most static, most single-threaded thing that works. Buy dynamism (concurrency, reference semantics, existentials, unsafe pointers) only where you can name the reason.**

Move down a level only with a reason you can state:

| Need         | Reach for               | Move down only when                                        |
| ------------ | ----------------------- | ---------------------------------------------------------- |
| Data         | `struct` / `enum`       | you need identity, sharing, or inheritance                 |
| Abstraction  | concrete type           | you have repeated code across types                        |
| Polymorphism | `some P` (generic)      | you need heterogeneous storage → `any P`                   |
| Execution    | main actor, synchronous | profiling shows a hang → `async` → `@concurrent` → `actor` |
| Memory       | `Array`, `String`       | profiling shows the cost → `InlineArray`, `Span`           |
| Safety       | safe API                | C interop or a measured hot path → `Unsafe*`               |

---

## 1. Model data with value types

- **Default to `struct` and `enum`. Use `class` only for identity, shared mutable state, inheritance, or resource lifetime.** A window or database connection has identity. A `Point` does not.
- **`let` by default; `var` only when you mutate.**
- **A struct with a mutable reference-type property is neither a value nor a reference.** Keep the referenced type immutable, expose only computed properties that forward to it, or hold it as a `private` stored property behind copy-on-write.
- **Copy-on-write gives out-of-line storage and value semantics.** Wrap a final class in a struct and check `isKnownUniquelyReferenced(&storage)` before mutating; copy first if not unique. This is how `Array`, `String`, and `Dictionary` work.
- **Enums model fixed sets and mutually exclusive state.** Replace optional stored properties (`isSharing`, `selectedRows`, `shareTarget`) with one `enum State`. Invalid combinations become unrepresentable and state changes atomically.
- **A struct whose stored properties are all value types has value semantics for free.** Undo, diffing, and restoration become one code path.

```swift
struct Material {                       // value semantics preserved
  var roughness: Double
  private var _texture: Texture         // a class

  var color: Color {
    get { _texture.color }
    set {
      if !isKnownUniquelyReferenced(&_texture) { _texture = Texture(copying: _texture) }
      _texture.color = newValue
    }
  }
}
```

**Noncopyable types** (`~Copyable`) express unique ownership: a file descriptor, a bank transfer, an open resource. Suppressing the copy turns "must not run twice" into a compile error and makes `deinit` on a struct meaningful. Mark the finishing method `consuming` so the compiler proves it is the last use. Parameter ownership is explicit: `borrowing` (read-only, default), `consuming` (takes it), `inout`/`mutating` (temporary write access).

---

## 2. Errors and optionals: make failure paths visible

Three points: error sources are marked so they can't surprise you; errors carry context to act on; **recoverable errors differ from programmer mistakes**.

- **Recoverable → `throw`. Programmer mistake → `precondition`/`fatalError`.** An out-of-bounds index means the code is wrong and must halt before the bug becomes a security issue.
- **Enums with associated values make the best error types.** `case duplicateFriend(String)` beats `case duplicateFriend`.
- **`guard` for error conditions** (it forces the exit path). `if let` for the ordinary unwrap.
- **Typed throws (`throws(MyError)`)** suit internal functions, error-forwarding generics, and constrained environments where boxing `any Error` costs too much. Public API keeps untyped `throws` to stay free to change the error type later. `throws` is `throws(any Error)`, and non-throwing is `throws(Never)`, which lets `map` abstract over both.
- **Force-unwrap only where you can state the invariant.** Prefer a failing `#require`/`precondition` with a message over a bare `!`.

---

## 3. Concurrency: stay single-threaded until profiling says otherwise

This is the section agents get wrong most, because the model changed in Swift 6.2.

Start every app on the main thread. Most apps never need to leave it.

**The progression. Do not skip steps.**

1. **Single-threaded on the main actor.** No concurrency. Fine for most apps.
2. **`async`/`await`** to hide latency (network, disk). Still no concurrency of your own: SDK APIs like `URLSession.data(from:)` offload for you.
3. **`@concurrent`** to move *your* expensive work off the main thread, only after Instruments shows a hang.
4. **`actor`** to move *state* off the main actor, only when main-actor state forces tasks to hop back constantly.

**Build settings first.** Enable **Approachable Concurrency** in every project. For app and UI modules, also set **Default Actor Isolation** to **MainActor** (the default for new app projects in Xcode 26; it removes most `@MainActor` annotations). In a package: `swiftSettings: [.defaultIsolation(MainActor.self)]`. **Never set main-actor-by-default for a general-purpose library.** Libraries ship `nonisolated` APIs and let clients decide where work runs.

### The rule that changed

**In Swift 6.2, marking a function `async` does *not* move it off the current actor.** It runs where it was called from. This is what makes the natural code data-race free by default.

- **`@concurrent`** always switches to the concurrent thread pool. Use it on *your* CPU-heavy work.
- **`nonisolated`** runs wherever it is called from. It is the right default for library APIs, because the caller decides. On a type it makes all members nonisolated (Swift 6.1+).
- Neither: stays on the caller's actor.

```swift
nonisolated struct PhotoProcessor {          // decoupled from the main actor
  @concurrent                                // guaranteed to run in the background
  func process(_ data: Data) async -> ProcessedPhoto {
    async let sticker = extractSticker(data)  // two independent jobs, in parallel
    async let colors  = extractColors(data)
    return await ProcessedPhoto(sticker: sticker, colors: colors)
  }
}
```

- **Profile before you offload** (Instruments: Time Profiler, hangs). If code can get faster without concurrency, do that first. Concurrency has real cost: task allocation, scheduling, reasoning.
- **Don't spawn a task for trivial work.** A child task to read a `UserDefaults` value costs more than it saves.
- **One task per end-to-end operation.** Work that must happen in order goes in one task; independent operations get separate tasks so the runtime can interleave them.
- **`await` is a suspension point and breaks atomicity.** State can change while you are suspended, and you may resume on a different thread. Re-check assumptions after every `await`. Never hold a lock across one. Never rely on thread-local storage across one.

### Actor reentrancy

Actors guarantee mutual exclusion, not transactions. Other work runs between two `await`s on the same actor.

- **Mutate actor state in synchronous methods.** Sync code on an actor runs to completion: that is your transaction boundary.
- **Keep async actor methods thin**, composed of sync transactional operations, leaving the actor consistent at every `await`.
- Classic bug: check cache → `await` download → write cache. Two tasks miss, both download, the second clobbers the first. Re-check after the `await`, or dedupe the in-flight work.
- **Actors are not FIFO.** They run highest-priority work first, to avoid priority inversion. For ordering, use a task (runs start to finish) or an `AsyncStream`.

---

## 4. Sendable and sharing data

`Sendable` marks a type safe to share across isolation domains. The compiler checks it at every task and actor boundary.

- **Value types are `Sendable` when their storage is**, inferred automatically for non-public types. **Public types never get inferred sendability:** marking one `Sendable` is a promise to your clients, so Swift makes you write it.
- **Actors and `@MainActor` classes are implicitly `Sendable`.**
- **Most model classes are neither `@MainActor` nor `Sendable`.** Keeping them non-`Sendable` on purpose prevents half the model mutating on the main thread while the other half mutates in the background. If they must leave the main actor, make them `nonisolated`, not `Sendable`.
- **You can still *send* a non-`Sendable` object across domains** if the sender stops using it. Finish all mutations before the handoff.
- Closures capture state too. Mark a function type `@Sendable` only if it genuinely crosses domains.
- **`@unchecked Sendable` is a promise the compiler can't check.** Reserve it for types with real internal synchronization (a `Mutex`, a lock). `nonisolated(unsafe)` on a global is a last resort, not a warning silencer.

**On a data-race error, work down this list:**

1. **Don't share it.** Move the shared object into a local so each job gets its own instance. This fixes most real errors.
2. **Make it a `Sendable` value type**, so "sharing" is really copying.
3. **Isolate it to an actor**: the main actor, or your own.
4. Only then reach for `Mutex`/`Atomic` from the `Synchronization` module (stored in `let` properties), or `@unchecked Sendable`.

**Globals and statics are the most common source.** Preference order: make it a `let`; put it on `@MainActor`; wrap it in a `Mutex`; `nonisolated(unsafe)`. Globals in Swift are initialized lazily and atomically, unlike C.

**Bridging old callback APIs:** annotate delegate protocols with `@MainActor` if you own them. If not, mark the method `nonisolated` and use `MainActor.assumeIsolated { }`. It asserts rather than hops, so it traps loudly instead of racing silently. `@preconcurrency` on the conformance is the shorthand. Use `@preconcurrency import` to silence sendability warnings from an unmigrated module temporarily; they return, correctly, once it migrates.

---

## 5. Structured concurrency

Always prefer structured tasks.

Structured tasks (`async let`, task groups) are scoped like local variables: they can't outlive the block, are awaited automatically, and inherit cancellation, priority, and task-locals through the task tree. Unstructured tasks (`Task { }`, `Task.detached`) get none of that.

- **`async let`** for a fixed, statically known number of children.
- **`withTaskGroup`** when the number is dynamic. Groups conform to `AsyncSequence`, so you iterate results as they land. Use **`withDiscardingTaskGroup`** when children return nothing: it frees each child's resources immediately and cancels siblings on the first error.
- **`Task { }`** only when the work's lifetime doesn't fit a scope: a delegate callback, a button tap, a view appearing. It inherits isolation and priority; you manage cancellation yourself.
- **`Task.detached`** almost never. It inherits nothing. If you need a detached root, put a task group *inside* it instead of detaching repeatedly.

**Cancellation is cooperative.** Cancelling sets a flag; it stops nothing. Check `Task.isCancelled` or `try Task.checkCancellation()` before starting expensive work, including in synchronous helpers. For suspended work (an `AsyncSequence`'s `next()`), use `withTaskCancellationHandler`. The handler runs immediately and concurrently with the body, so the state it touches needs real synchronization (an atomic or a lock, not an actor, since an actor cannot guarantee ordering).

**Bound your concurrency.** Don't fan out one child per item over an unbounded list. Start N children, then add one each time one finishes.

**Task-local values** (`@TaskLocal`) propagate context such as a request ID or trace span down the task tree without threading a parameter through every signature. Make them optional so unbound reads have a default.

**Bridging callbacks:** `withCheckedContinuation` / `withCheckedThrowingContinuation`. The contract is **resume exactly once on every path**. Never resuming hangs the caller forever; resuming twice is fatal. For delegate APIs that fire later, store the continuation and nil it out when you resume. (Swift 6.4, unreleased, adds a `Continuation` type that checks single resumption at compile time.)

**`AsyncSequence`:** iterate with `for await` / `for try await`. Adapt a handler- or delegate-based API with `AsyncStream` / `AsyncThrowingStream`: construct the source inside the closure, `yield` from the handler, and clean up in `onTermination`.

---

## 6. Concurrency in SwiftUI

- **`View` is `@MainActor`-isolated**, and so is everything it contains, including `@State`. You almost never need `@MainActor` on a view or view model. With main-actor-by-default you can delete the ones you have.
- **SwiftUI deliberately runs some code off the main thread** to keep frames cheap. The signal is `@Sendable` in the API signature: `visualEffect`, `Shape.path(in:)`, `Layout` requirements, `onGeometryChange`. On an isolation error inside one of those closures, **don't capture `self`. Copy the one value you need into the capture list.**

```swift
.visualEffect { [pulse] effect, proxy in    // copy the Bool, don't capture self
  effect.blur(radius: pulse ? 2 : 0)
}
```

- **SwiftUI's action callbacks are synchronous on purpose.** Time-sensitive updates, like starting an animation on a gesture or scroll, must happen on the same frame as the event. Put the `withAnimation` state change in the synchronous callback; open a `Task` only for the long-running work that follows.
- **Put state on the seam between UI and async work.** The view starts a task; the async layer does a synchronous mutation when it finishes; the UI reacts. View logic stays synchronous, and the async logic is testable without importing SwiftUI.

---

## 7. Protocols and generics

Don't start with a class. **Don't start with a protocol either.**

The workflow: **write concrete types → notice repeated code → factor the shared capability into a protocol → write generic code against it.** Overloads with near-identical bodies signal it is time to generalize.

- **A protocol with no per-type customization is wasted.** If every conformance would use the same default, write a constrained extension on an existing protocol instead. Elaborate hierarchies ("type zoology") cost compile time and binary size and buy nothing.
- **Prefer has-a to is-a.** If only some operations make sense for your type, wrap it in a generic struct and expose exactly the API you mean (`GeometricVector<Storage: SIMD>`, not `GeometricVector: SIMD`).
- **A protocol requirement is a customization point** (dynamic dispatch; a conformer's implementation wins everywhere). **A method only in an extension is static:** a conformer's version *shadows* rather than overrides, and code that only knows `any P` calls the extension's. If a type should customize it, make it a requirement.
- **Composition over inheritance.** Class inheritance is monolithic, intrusive (you inherit stored properties and initializer complexity), and leaves unwritten contracts about overrides and `super` calls. Compose small values instead.
- **A forced downcast is a smell.** It usually means a type relationship was lost to a class hierarchy or an existential.

### `some` vs `any`

- **Write `some P` by default. Change to `any P` when you must store arbitrary types.** Same discipline as `let` before `var`.
- `some P`: one fixed underlying type per scope. You keep every type relationship, including associated types, and the compiler can specialize.
- `any P`: type-erased box; the dynamic type varies at runtime. Needed for heterogeneous collections, optional underlying types, and hiding the abstraction. The cost: associated-type relationships erase to their upper bounds, and calls are opaque to the optimizer.
- **You cannot call a method that takes an associated type on an `any P`.** Erasure works in producing position but not consuming position. Fix: pass the existential into a function taking `some P`. The compiler unboxes it, and inside that scope the type is fixed again.
- **Constrained existentials and opaque types** (`some Collection<Element>`, `any Collection<any Animal>`) hide `LazyFilterSequence<[Animal]>` while exposing the element type. Declare primary associated types on your own protocols (`protocol Container<Item>`) for what callers supply, not for implementation details like `Iterator`.
- **Same-type requirements in `where` clauses** pin relationships across protocols (`where Self.CropType.FeedType == Self`). Without them, wrong conformances compile.

---

## 8. API design: clarity at the point of use

Clarity at the point of use outranks every other goal here.

- **No type prefixes in Swift-only APIs.** Modules disambiguate. Keep prefixes only where the API mirrors an Objective-C one. Avoid very general names from specific frameworks.
- **Drop leading `get`** from async alternatives and from anything returning its result directly: `persistentPosts`, not `getPersistentPosts`.
- **Access control is documentation:** `private` (file), `internal` (module, the default), `package`, `public`. Being explicit at the boundary forces the sendability and API-evolution decisions above.
- **Model the domain so illegal states can't be spelled.** Private setters plus a validating mutating method; enums for closed sets; a strongly typed `UUID` instead of a `String`.
- **Property wrappers** factor out an *access policy* (`@Argument`, `@Published`, defensive copying, lazy, thread-local), so the declaration states the policy in one word. Combine with `@dynamicMemberLookup` on a key path to project through a wrapper (that is how `$binding.title` works).
- **Result builders** for declarative DSLs. **Macros** when the boilerplate is code the compiler could have written (§12).

---

## 9. Performance: measure, then choose

Low-level Swift cost comes from four sources. Know which one you pay:

1. **Function calls:** argument copies, static vs dynamic dispatch, call-frame allocation, blocked optimization.
2. **Memory layout:** inline vs out-of-line storage; dynamically sized types.
3. **Allocation:** global (free), stack (cheap: one subtraction), heap (expensive: search plus locking).
4. **Copies:** retains/releases and recursive struct copies.

**Do the algorithmic work first.** The largest wins are almost never micro-optimizations.

- **Know the complexity of what you call.** `Array.remove(at:)` is O(n), so calling it in a loop is O(n²). `removeAll(where:)` is O(n) total. Building `Data` by re-slicing per byte is O(n²); `popFirst()` is O(1). Both hid 100×+ regressions behind clean-looking code.
- **Chained `map`/`flatMap`/`filter` allocate an array per stage.** In a per-element hot loop, size the output once and write into it.
- **Then profile.** Use Instruments' Time Profiler and Allocations, run against a *test* (secondary-click the test's run button → Profile) so you measure exactly the code you care about. `platform_memmove` dominating means accidental copying; millions of transient allocations mean intermediate arrays; `swift_beginAccess` means runtime exclusivity checks; `swift_retain`/`swift_release` means reference-counting traffic.

**Concrete levers, roughly by payoff:**

- **`final` on classes you don't intend to subclass** turns dynamic dispatch static and unlocks inlining. Whole-module optimization can prove this and enables generic specialization.
- **Struct storage is inline; class storage is out-of-line.** A large struct with three reference-typed fields costs three retains *per copy*, versus one for a class. If you copy it a lot, use copy-on-write.
- **An `any P` existential has a 3-word inline buffer.** Larger values heap-allocate per copy. Give the large type indirect storage with copy-on-write and it fits again.
- **Homogeneous `[MyModel]` beats `[any Model]`:** densely packed, type info passed once, specializable.
- **Constraining a generic parameter to a class** (`T: AnyObject`) gives the compiler a known representation even without specialization.
- **`InlineArray<N, T>`** (Swift 6.2): fixed-size storage, elements inline, size in the type via value generics, no heap, no reference counting, no uniqueness or exclusivity checks. Wrong if it gets copied or shared.
- **`Span` / `RawSpan` / `OutputSpan`** (Swift 6.2) replace `withUnsafeBufferPointer` for direct access to contiguous storage. They are non-escapable, so the compiler ties their lifetime to the container: pointer performance with no lifetime bugs.
- **Moving stored properties out of a nested class into the parent struct** removes runtime exclusivity checks.
- **Shipped in Swift 6.3, once measured:** `@inline(always)` (pair with `final` on methods) and `@specialized(where T == ...)` (SE-0460) to pre-specialize a generic for hot concrete types.
- **Landing in Swift 6.4** (**unreleased**, see the note in §14): `borrow`/`mutate` accessors instead of `get`/`set` for large stored values, `UniqueArray`/`UniqueBox`, and `Ref`/`MutableRef` to hoist a repeated lookup out of a loop.

**Async functions** keep their state on a per-task slab allocator rather than the C stack, and split into partial functions at each suspension point. The cost is similar to sync functions with slightly higher call overhead, another reason not to make something `async` that has nothing to await.

**Hops to and from the main actor cost a real context switch.** Batch the work: push the loop *into* `loadArticles`/`updateUI` so they take arrays, instead of hopping twice per iteration.

---

## 10. ARC and object lifetime

- **An object's guaranteed lifetime ends at its last use, not at the closing brace.** Observed lifetimes are emergent and will change. Code that depends on when a `deinit` runs is a latent bug.
- **`weak`/`unowned` break reference cycles, nothing else.** Reading a `weak` after the strong owner's last use may legitimately give `nil`. Optional binding there is worse than force-unwrap: it turns a loud crash into a silent wrong answer.
- **Better than `weak`: don't build the cycle.** Factor shared data into a third type both sides reference, turning the cycle into a tree.
- **Next best: redesign the API** so the object is reachable only through a strong reference. `withExtendedLifetime` works but shifts correctness onto you; treat it as a patch, not a design.
- **Keep `deinit` side effects local.** Publishing metrics from `deinit` sequences against optimizer decisions. Use `defer` at the call site and leave `deinit` for verification.
- Xcode's **Optimize Object Lifetimes** build setting shortens observed lifetimes toward the guaranteed minimum and surfaces these bugs.

---

## 11. Testing: Swift Testing by default

Use **Swift Testing** for new tests. XCTest remains required for exactly three things: UI automation (`XCUIApplication`), performance metrics (`XCTMetric`), and tests that must be written in Objective-C or catch Objective-C exceptions.

- **`@Test` on any function**: global, static, or instance; `async`, `throws`, and global-actor-isolated all work.
- **`#expect(...)` takes ordinary expressions.** `#expect(a == b)`, `#expect(list.isEmpty)`, `#expect(!x.contains(y))` all capture and display subexpression values on failure.
- **`try #require(...)`** stops the test on failure and unwraps optionals safely. It replaces `continueAfterFailure = false` and is chosen per expectation.
- **Suites are `struct`s.** A fresh instance per test function, so state can't leak. Use `init` for setup; use a `class`/`actor` only when you need `deinit` for teardown. Nest suites to group.
- **Parameterize instead of copy-pasting or looping.** `@Test(arguments: [...])` runs each case independently, in parallel, individually re-runnable, with the failing argument named. Two collections give a cross product; use `zip()` for matched pairs.
- **Traits carry intent:** `.enabled(if:)` / `.disabled("reason")` for conditions (never comment a test out; a disabled test still compiles), `.bug(url)`, `.tags(...)`, `.timeLimit`, and `.serialized` only when a test genuinely can't run in parallel. Use `@available` rather than a runtime `#available` check so the library knows.
- **`withKnownIssue { }`** for a failure outside your control. It keeps compiling and running and tells you when the issue is fixed, unlike `.disabled`.
- **`confirmation`** for callbacks that fire N times; `withCheckedContinuation` for one-shot callbacks with no async overload.
- **Tests run in parallel, in randomized order, by default.** That surfaces hidden inter-test dependencies. Refactor rather than reach for `.serialized`.
- **Exit tests** (`#expect(processExitsWith: .failure) { ... }`) cover `precondition`/`fatalError` paths in an isolated child process. macOS, Linux, FreeBSD, Windows only.
- **Migrating:** both frameworks coexist in one target. Write new tests in Swift Testing today. **Test framework interoperability** (ST-0021; check your Xcode version) lets helpers that wrap `XCTFail` be called from Swift Testing tests and vice versa. Set the mode to **complete** or **strict** (not **limited**, never **none**) so cross-framework issues stay errors and point you at the `Issue.record` replacement.

---

## 12. Macros

Reach for a macro only when you are writing code the compiler could derive.

- **Macros are type-checked before expansion.** Misuse is a clean error at the call site, not a mess inside generated code.
- **Freestanding (`#foo`)** produce an expression or declaration. **Attached (`@Foo`)** augment a declaration in one of five roles: member, peer, accessor, member-attribute, conformance. Roles compose: `@Observable` is member + member-attribute + conformance.
- **Test macros as pure syntax-tree transforms** with `assertMacroExpansion`. It is the fastest loop. Set a breakpoint in `expansion` and `po` the syntax node to learn its shape.
- **Emit real diagnostics when the macro doesn't apply.** Throw an error, or use `context.addDiagnostic` for warnings and fix-its at a specific location. Never let a macro silently generate code that won't compile.
- Expanded code is ordinary Swift: inspectable ("Expand Macro"), debuggable, steppable.

---

## 13. Unsafe code and interop

- **"Unsafe" means the API cannot fully validate its input**, so violating its preconditions is undefined behavior, not a crash. Safe APIs trap deliberately; a clean fatal error is the safe outcome.
- **Prefer `Span` over `Unsafe*Pointer`.** Since Swift 6.2 there is a safe, non-escaping, equally fast way to reach contiguous storage. Reserve raw pointers for C interop.
- If you must use pointers: keep the unsafe region small, use **buffer** pointers (address + count) so bounds are tracked, never let a pointer escape the closure that vends it, and run the **Address Sanitizer**.
- Enable **strict memory safety** in security-critical modules. It forces every unsafe use to be acknowledged in source, which makes an audit possible. Swift 6.4's `@diagnose` attribute (unreleased) turns it on per function.
- **Interop is bidirectional and incremental.** C, Objective-C, and C++ types map into Swift directly (including C++ value semantics, containers as Swift collections, and move-only types as `~Copyable`). Swift 6.3's `@c` attribute exposes Swift functions back to C (with `@implementation` when the declaration already exists in a header). Adopt Swift one file at a time; don't rewrite.

---

## 14. Modern syntax you should be using

Agents routinely write the older, longer form of all of these.

**Rows marked ⚠ are Swift 6.4, which has not shipped.** The current release is 6.3.x. Their proposals are accepted and implemented in main, so they are safe to plan around and unsafe to write today. Check the project's toolchain, and prefer the older form if it targets 6.3 or earlier.

| Instead of                                                            | Write                                                                                                    | Since |
| --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- | ----- |
| Nested ternaries; an immediately-called closure to initialize a `let` | `if`/`switch` **expressions**                                                                            | 5.9   |
| Overloads for 1, 2, 3… arguments                                      | **parameter packs** (`each T`), and `for` over a pack                                                    | 5.9   |
| `ObservableObject` + `@Published` on every property                   | **`@Observable`**                                                                                        | 5.9   |
| Polling an object for changes                                         | **`Observations { ... }`**: an `AsyncSequence` of transactional updates                                  | 6.2   |
| `NotificationCenter` with stringly-typed `userInfo`                   | concrete notification types (`MainActorMessage` / `AsyncMessage`)                                        | 6.2   |
| `Process` + pipes for scripting                                       | the **Subprocess** package (`AsyncBufferSequence.strings()` for line-by-line output; 1.0 lands with 6.4) | 6.2+  |
| Hand-rolled string index math                                         | **Swift Regex**: literals for brevity, `RegexBuilder` for structure                                      | 5.7   |
| `[String]` of fixed size in a hot path                                | **`InlineArray<N, T>`**                                                                                  | 6.2   |
| `withUnsafeBufferPointer`                                             | **`.span`** / **`.bytes`** (`RawSpan`) / `OutputSpan`                                                    | 6.2   |
| Manual `Task.isCancelled` juggling to finish a write                  | `Task` **cancellation shield** (SE-0504)                                                                 | 6.4 ⚠ |
| Rebuilding a dictionary by hand to use the key                        | **`mapKeyedValues`**                                                                                     | 6.4 ⚠ |
| `@available(iOS ..., macOS ..., tvOS ..., watchOS ..., visionOS ...)` | **`@available(anyAppleOS ...)`**                                                                         | 6.4 ⚠ |
| `Rocket.SaturnV` when a type shadows a module                         | **module selector** `Rocket::SaturnV`                                                                    | 6.3   |
| Blanket "warnings as errors"                                          | **`@diagnose`** per declaration / warning group                                                          | 6.4 ⚠ |
| `@unchecked Sendable` because of a `weak var`                         | `weak let`; or state non-sendability with **`~Sendable`**                                                | 6.4 ⚠ |
| Manually parsing binary formats with pointers                         | **Swift Binary Parsing** (`ParserSpan`, overflow-checked parsing initializers)                           | 6.2   |
| Awkward test function names                                           | **raw identifiers**: `` @Test func `fruits have a tropical climate`() ``                                 | 6.0   |

Also: **Swift Regex parsers compose with Foundation's real parsers** (`.date(...)`, `.currency(...)`). Never hand-roll date or number parsing inside a regex. Make the locale explicit rather than inheriting the system's. Use `NegativeLookahead` or `Local` (atomic groups) to stop a pattern backtracking across a whole input.

---

## 15. Migrating an existing codebase to Swift 6

The order matters. Mixing steps is how migrations stall.

1. **Build with the new compiler first.** Source compatibility means this should just work, in Swift 5 mode.
2. **Per target, enable complete concurrency checking** (Swift 5 mode plus all Swift 6 warnings). Start with the **UI/app layer**, not the frameworks below it. Much of it is already main-actor-annotated by the SDK, so the fix rate is high.
3. **Fix the warnings, cheapest first.** Expect hundreds of warnings from a handful of root causes: `var` globals that should be `let`, free functions that belong on `@MainActor`, one public struct that needs `: Sendable`. A single line can clear dozens.
4. **Flip the target to the Swift 6 language mode** to lock the work in.
5. **Move to the next target and repeat.**
6. **Refactor afterwards, separately.** Never combine a significant refactor with enabling data-race safety; you'll have to back out both.

You can turn strict checking back off and ship: every fix you made is a genuine improvement that survives. Enable **Approachable Concurrency** and, for app modules, main-actor-by-default *before* you start. Both dramatically reduce the number of errors, and Xcode ships migration tooling that applies many of the changes for you (swift.org/migration).

---

## Objetivo
Aplicar a skill de forma reutilizavel, seguindo o conteudo abaixo.

## Workflow
Seguir as secoes deste arquivo na ordem em que aparecem.

## Saida obrigatoria
Relatar as decisoes tomadas e os valores exatos aplicados.

## Criterios de aceite
Cumprir as regras e anti-padroes desta skill, sem violacao sem justificativa.
