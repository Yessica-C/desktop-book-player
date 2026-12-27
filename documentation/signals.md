# Signal and effect map

This is a static map of the current application source, including working-tree changes, not a runtime trace. It covers all **8 custom signal declarations** and **21 Qt signal sources explicitly connected by application code**. Repeated library rows share the same wiring pattern. It does not enumerate unused inherited Qt signals or internal Qt connections.

## Reading the charts

- Solid arrows with signal labels represent explicit signal connections.
- Solid unlabeled arrows represent ordinary calls or immediate effects.
- Dashed arrows represent conditional or backend-dependent consequences, not necessarily queued delivery.
- Branches show fan-out, not a guarantee of asynchronous event order.
- `TODO` and `no listener` mark real endpoints in the current implementation.
- Positions, durations, and skip offsets are milliseconds.

## 1. Playback requests and stop

Sources: [entry UI](../src/desktop_book_player/ui/components/library_entry_component.py), [library panel](../src/desktop_book_player/ui/components/library_panel_component.py), [audio controls](../src/desktop_book_player/ui/components/audio_controls_component.py), [window wiring](../src/desktop_book_player/ui/main_window.py), [playback service](../src/desktop_book_player/services/playback_service.py).

```mermaid
flowchart TD
    entry["LibraryEntryComponent.play_button"] -->|"clicked → lambda"| request["emit entry.playback_requested(entry_id)"]
    request -->|"playback_requested(object) → panel.playback_requested.emit"| panel["emit LibraryPanelComponent.playback_requested(entry_id)"]
    panel -->|"playback_requested(object)"| toggle["PlaybackService.toggle_playback(entry_id or None)"]
    play["AudioControlsComponent.play_button"] -->|"clicked → lambda"| current["emit controls.playback_requested(None)"]
    current -->|"playback_requested(object)"| toggle
    toggle --> branch{"New non-None entry ID?"}
    branch -->|yes| lookup["Find entry; validate ID and audio files"]
    lookup --> new["set_source(first audio file); select entry; read saved position"]
    new --> pending["Store pending position and autoplay=True; call _finish_loading"]
    branch -->|no| waiting{"Pending start?"}
    waiting -->|yes| flip["Invert pending autoplay flag"]
    waiting -->|no| playing{"Currently playing?"}
    playing -->|yes| pause["player.pause()"]
    playing -->|no, source nonempty| resume["player.play()"]
    playing -->|no, source empty| noop["No action"]
    lookup -.->|"Invalid ID / no audio files"| error["Raise IndexError / ValueError"]
    stop["AudioControlsComponent.stop_button"] -->|"clicked → stop_requested.emit"| stopSignal["emit controls.stop_requested()"]
    stopSignal -->|"stop_requested()"| unload["PlaybackService.stop()"]
    unload --> reset["Clear selection and pending start; stop player; clear source"]
    reset --> notify["Emit state_changed(); emit source_changed(No audio selected)"]
```

`set_source` also clears the previous selection and pending start before calling `player.setSource`. Backend signals caused by play, pause, stop, seek, and source changes feed chart 2. `stop` retains audio preference fields.

## 2. Media-player events, state, and source labels

Sources: [playback service](../src/desktop_book_player/services/playback_service.py), [audio controls](../src/desktop_book_player/ui/components/audio_controls_component.py).

```mermaid
flowchart LR
    player["PlaybackService.player : QMediaPlayer"] -->|"playbackStateChanged"| timer["_sync_tick_timer(state)"]
    timer --> timerEffect["Playing: start 1000 ms timer if inactive; otherwise stop timer"]
    player -->|"playbackStateChanged"| update["_update_state(*args)"]
    player -->|"sourceChanged"| update
    player -->|"errorOccurred"| update
    player -->|"positionChanged"| update
    player -->|"durationChanged"| update
    player -->|"seekableChanged"| update
    update --> snapshot["Replace snapshot: playing, available, error, position, duration, seekable"]
    snapshot --> state["emit state_changed()"]
    state -->|"state_changed()"| render["AudioControlsComponent._render_state()"]
    render --> timeline["Refresh duration, position, labels, Play/Pause text and icon"]
    render --> prefs["Refresh volume, mute and speed controls from snapshot"]
    render --> status["Refresh availability and error / no-audio status"]
    player -->|"sourceChanged"| source["_source_changed(QUrl)"]
    source --> name["emit source_changed(source.fileName())"]
    init["PlaybackService.__init__"] --> initial["emit source_changed(No audio selected)"]
    stop["PlaybackService.stop()"] --> state
    stop --> initial
    name -->|"source_changed(str)"| label["AudioControlsComponent.set_playback_text(text)"]
    initial -->|"source_changed(str)"| label
    label --> text["Set playback label text"]
    player -->|"mediaStatusChanged"| finish["_finish_loading(*args): see chart 3"]
    player -->|"seekableChanged"| finish
    player -->|"durationChanged"| finish
    player -->|"errorOccurred"| cancel["_cancel_pending_start(): clear pending start"]
```

The constructor's initial `source_changed` emission happens before the controls subscribe. The controls explicitly initialize their label from the current source (or `Playback`) and call `_render_state`; those are ordinary calls, not signal deliveries. Clearing the source can emit an empty filename before `stop` explicitly emits `No audio selected`.

UI availability: Play and Stop require a source; seek and skip controls additionally require seekability and positive duration. Rendering uses `blockSignals(True/False)` around programmatic seek, volume, mute, and speed updates so those updates do not feed commands back to the service. Position rendering is skipped while the seek slider is held down.

## 3. Deferred resume after loading

Source: [playback service](../src/desktop_book_player/services/playback_service.py).

```mermaid
flowchart TD
    player["QMediaPlayer"] -->|"mediaStatusChanged / seekableChanged / durationChanged"| finish["_finish_loading(*args)"]
    request["toggle_playback(new entry): direct call"] --> finish
    finish --> invalid{"InvalidMedia?"}
    invalid -->|yes| cancel["Clear pending start"]
    invalid -->|no| ready{"Pending start exists AND status is LoadedMedia or BufferedMedia?"}
    ready -->|no| wait["Return without starting"]
    ready -->|yes| seekable{"Saved position > 0 AND not seekable or duration <= 0?"}
    seekable -->|yes| wait
    seekable -->|no| clear["Read pending position and autoplay; clear pending start first"]
    clear --> seek["player.setPosition: clamp saved position to 0..duration"]
    seek --> autoplay{"Autoplay requested?"}
    autoplay -->|yes| play["player.play()"]
    autoplay -->|no| loaded["Leave source loaded without starting it"]
    player -->|"errorOccurred"| cancelError["_cancel_pending_start(*args)"]
    cancelError --> cancel
```

The saved-position wait condition is `position > 0 and (not isSeekable() or duration <= 0)`. Pending state is cleared before seeking or playing because those operations can synchronously emit further player signals. Delivery timing beyond these explicit guards depends on Qt and the media backend.

## 4. Seek, skip, and preference controls

Sources: [audio controls](../src/desktop_book_player/ui/components/audio_controls_component.py), [playback service](../src/desktop_book_player/services/playback_service.py).

```mermaid
flowchart LR
    rewind["rewind_button"] -->|"clicked → lambda"| back["service.skip(-30000)"]
    forward["forward_button"] -->|"clicked → lambda"| next["service.skip(30000)"]
    back --> offset["seek(player.position() + offset)"]
    next --> offset
    offset --> seek["PlaybackService.seek(position)"]
    slider["seek_slider"] -->|"sliderMoved → lambda"| preview["Format position; update elapsed label only"]
    slider -->|"sliderReleased → lambda"| release["service.seek(slider.value())"]
    release --> seek
    slider -->|"valueChanged"| changed["_seek_changed(position)"]
    changed -.->|"Not dragging AND position differs from snapshot"| seek
    seek --> allowed{"Source available AND seekable?"}
    allowed -->|yes| clamp["player.setPosition: clamp to 0..state.duration; return True"]
    allowed -->|no| reject["Return False; no seek"]
    clamp -.->|"Backend position update"| position["player.positionChanged → chart 2"]
    volume["volume_slider"] -->|"valueChanged → lambda"| setVolume["service.set_volume(value / 100)"]
    setVolume --> todoVolume["TODO: no backend or state change"]
    mute["mute_button"] -->|"toggled"| setMute["service.set_muted(bool)"]
    setMute --> todoMute["TODO: no backend or state change"]
    speed["speed_slider"] -->|"valueChanged"| rate["_request_rate(value)"]
    rate --> local["_rate_changed(value / 20): update speed display"]
    rate --> setRate["service.set_playback_rate(value / 20)"]
    setRate --> todoRate["TODO: no backend or state change"]
```

The preference signals are connected, but their service handlers contain only TODO docstrings. The speed display changes locally; later state rendering restores the unchanged snapshot rate. No audio-output volume/mute change signals or player rate-change signal are subscribed to by application code.

## 5. Import and library refresh

Sources: [app wiring](../src/desktop_book_player/app.py), [main window](../src/desktop_book_player/ui/main_window.py), [file dialog](../src/desktop_book_player/ui/dialouges/import_file_dialog.py), [library service](../src/desktop_book_player/services/library_service.py), [library panel](../src/desktop_book_player/ui/components/library_panel_component.py).

```mermaid
flowchart TD
    action["File → Import action; shortcut Ctrl+O"] -->|"triggered"| show["MainWindow.show_import_dialog()"]
    show --> open["import_dialog.open(): nonblocking picker"]
    picker["ImportFileDialog"] -->|"fileSelected(str) → app lambda"| add["LibraryService.add_entry(filename, defaults, file path)"]
    open -.->|"User selects a file"| picker
    add --> metadata["Read metadata and optional cover; append entry; advance ID"]
    metadata --> signal["emit entries_changed()"]
    load["load_from_file(): successfully restore saved entries"] --> signal
    progress["update_playback_position(): update saved position"] --> signal
    title["update_title(): replace title"] --> signal
    cover["set_thumbnail(): replace cover path"] --> signal
    signal -->|"entries_changed() → app lambda"| refresh["library.refresh_panel(window.homepage.library_panel)"]
    refresh --> rebuild["Clear panel; rebuild every entry row and its playback-request connection"]
    add --> save["save_to_file(): write library JSON"]
    progress --> save
    title --> save
    cover --> save
```

The signal emission precedes `save_to_file` in the four mutating methods; saving is a direct call, not a listener to `entries_changed`. Loading does not save. Startup calls `load_from_file` before connecting `entries_changed`, then explicitly calls `refresh_panel` after constructing the window. Missing saved files return without an emission. Cancelling the picker does not emit `fileSelected` or import a file. No UI signal currently calls `update_title` or `set_thumbnail`.

## 6. Timer, progress publication, and persistence cascade

Sources: [playback service](../src/desktop_book_player/services/playback_service.py), [library service](../src/desktop_book_player/services/library_service.py), [app wiring](../src/desktop_book_player/app.py).

```mermaid
flowchart TD
    timer["PlaybackService._tick_timer; interval 1000 ms"] -->|"timeout"| tick["playback_tick()"]
    tick --> playing{"Player still PlayingState?"}
    playing -->|no| stop["Stop timer; return"]
    playing -->|yes| update["_update_state()"]
    update --> state["emit state_changed() → controls._render_state()"]
    update --> publish["emit playback_position_changed(position, duration)"]
    publish --> unused["No application listener connected"]
    publish --> selected{"selected_track is not None?"}
    selected -->|no| done["No library persistence"]
    selected -->|yes| persist["library.update_playback_position(entry ID, state.position)"]
    persist --> entries["emit entries_changed() → app lambda → refresh_panel()"]
    entries --> rebuild["Rebuild entire library panel"]
    persist --> save["save_to_file()"]
```

The arrow from publication to the selection check shows continuation inside `playback_tick`, not a connection from `playback_position_changed`. Progress persistence is called directly. During playback of a selected library entry, each timer callback therefore also causes a full panel refresh and JSON save. The timer is enabled or stopped by `player.playbackStateChanged` through `_sync_tick_timer` (chart 2).

## Complete custom-signal inventory

| Owner and signal | Payload / emission sites | Connected receiver and effect | Chart |
| --- | --- | --- | --- |
| `AudioControlsComponent.playback_requested` | `object`: `None`, from Play click | `PlaybackService.toggle_playback`: toggle current source or pending autoplay | 1 |
| `AudioControlsComponent.stop_requested` | No arguments, forwarded from Stop click | `PlaybackService.stop`: unload and notify | 1 |
| `LibraryEntryComponent.playback_requested` | `object`: entry ID, from row Play click | `LibraryPanelComponent.playback_requested.emit`: forward ID | 1 |
| `LibraryPanelComponent.playback_requested` | `object`: forwarded entry ID | `PlaybackService.toggle_playback`: select/resume entry or toggle | 1 |
| `PlaybackService.state_changed` | No arguments; `_update_state`, `stop` | `AudioControlsComponent._render_state`: refresh controls from snapshot | 2, 6 |
| `PlaybackService.source_changed` | `str`: filename from `_source_changed`; placeholder from constructor and `stop` | `AudioControlsComponent.set_playback_text`: update label | 2 |
| `PlaybackService.playback_position_changed` | `(int, int)`: position and duration from playing `playback_tick` | **No connected receiver in application source** | 6 |
| `LibraryService.entries_changed` | No arguments; `add_entry`, successful `load_from_file`, `update_playback_position`, `update_title`, `set_thumbnail` | App lambda calls `refresh_panel`: rebuild library rows | 5, 6 |

## Complete connected Qt-signal inventory

Each row identifies a distinct emitting object and signal. Multiple receivers in a row are separate explicit connections.

| Emitter and signal | Connected receiver(s) / effect | Chart |
| --- | --- | --- |
| `LibraryEntryComponent.play_button.clicked` | Lambda emits row `playback_requested(entry_id)` | 1 |
| `AudioControlsComponent.play_button.clicked` | Lambda emits controls `playback_requested(None)` | 1 |
| `AudioControlsComponent.stop_button.clicked` | `stop_requested.emit` | 1 |
| `AudioControlsComponent.rewind_button.clicked` | Lambda calls `service.skip(-30000)` | 4 |
| `AudioControlsComponent.forward_button.clicked` | Lambda calls `service.skip(30000)` | 4 |
| `AudioControlsComponent.seek_slider.sliderMoved` | Lambda previews formatted elapsed time | 4 |
| `AudioControlsComponent.seek_slider.sliderReleased` | Lambda seeks to slider value | 4 |
| `AudioControlsComponent.seek_slider.valueChanged` | `_seek_changed`: seek if not dragging and value differs | 4 |
| `AudioControlsComponent.volume_slider.valueChanged` | Lambda scales to 0..1 and calls TODO `set_volume` | 4 |
| `AudioControlsComponent.mute_button.toggled` | TODO `service.set_muted` | 4 |
| `AudioControlsComponent.speed_slider.valueChanged` | `_request_rate`: scale by 1/20, update display, call TODO service setter | 4 |
| `MainWindow` local `import_action.triggered` | `show_import_dialog`: open picker | 5 |
| `MainWindow.import_dialog.fileSelected` | App lambda calls `library.add_entry` | 5 |
| `PlaybackService._tick_timer.timeout` | `playback_tick`: publish state/progress; conditionally persist | 6 |
| `PlaybackService.player.playbackStateChanged` | `_sync_tick_timer`; `_update_state` | 2 |
| `PlaybackService.player.sourceChanged` | `_update_state`; `_source_changed` | 2 |
| `PlaybackService.player.errorOccurred` | `_update_state`; `_cancel_pending_start` | 2, 3 |
| `PlaybackService.player.positionChanged` | `_update_state` | 2 |
| `PlaybackService.player.durationChanged` | `_update_state`; `_finish_loading` | 2, 3 |
| `PlaybackService.player.seekableChanged` | `_update_state`; `_finish_loading` | 2, 3 |
| `PlaybackService.player.mediaStatusChanged` | `_finish_loading` | 3 |

## Boundaries and maintenance

- The generated entry UI calls `QMetaObject.connectSlotsByName(Form)`. No matching `on_<object>_<signal>` handlers exist in the inspected application source, so it adds no identified application handler to this map.
- The entry cover and wrapping label override `resizeEvent`; those are Qt event handlers, not signal connections.
- Startup initialization and direct method calls are distinguished from signals throughout the charts. Backend-generated signals may occur during those calls; this document does not claim a fixed backend emission sequence.
- When changing a `Signal` declaration, `.emit`, `.connect`, automatic slot, or signal-blocking section, update the corresponding chart and inventory together. Signals sharing a name on different objects remain separate entries.
