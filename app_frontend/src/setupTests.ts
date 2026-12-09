import '@testing-library/jest-dom'
import { TextDecoder, TextEncoder } from 'util'

// react-router v7 needs these, CRA's jsdom doesn't provide them.
Object.assign(global, { TextEncoder, TextDecoder })
